#!/bin/bash
# autopr-dedupe: decide whether this autopr run does the pipeline's work or
# ends green because it was dispatched while another autopr run was in flight
# (the box timer and a late fallback mark fired around the same hour, or a
# dispatch by hand landed mid-run). the group queues such a run behind the one
# in flight, so by the time this check reads the list that run has usually
# completed: its completion (updatedAt) is what tells whether it was still in
# flight when this run was created. a run sharing this run's created second is
# ordered by run id; one whose completion shares that second reads as ended.
# with several earlier runs in flight, the verdict names the earliest one: the
# group runs the live run and cancels the pending run a newer dispatch
# displaces.
# a completed run's completion sorts after its creation (measured 2026-12-02:
# 0 of the last 200 completed autopr runs have updatedAt <= createdAt), so a
# row whose completion sorts before its creation is a broken read, never a
# real run; one in the same second reads as ended in that second.
#
# arg:   this run's id (GITHUB_RUN_ID)
# stdin: `gh run list --workflow autopr --json databaseId,status,createdAt,updatedAt`
#        (newest first; must hold this run exactly once)
# out:   "run", or "skip <id>" naming the earliest earlier run in flight at this
#        run's creation; exit 0 on a decided verdict, nonzero when the list is
#        not one JSON array, lacks this run or holds it twice, a row's
#        databaseId is not an integer or its status is outside the run-status
#        enum GitHub reports, a timestamp does not parse, or a completed run's
#        completion sorts before its creation, so a broken check reds its job
#        instead of guessing
set -euo pipefail
jq -ner --argjson this_id "$1" '
  def run_statuses: ["queued", "in_progress", "completed", "requested", "waiting", "pending"];
  def status_enum: run_statuses | join(", ");
  [inputs]
  | if length == 1 then .[0]
    else error("expected one gh run list array on stdin, got \(length) json values") end
  | map(
      .status as $status
      | if (.databaseId | type) != "number" or .databaseId != (.databaseId | floor) then
          error("autopr run \(.databaseId | tojson) has a databaseId that is not an integer")
        elif ($status | type) != "string" or (run_statuses | index($status)) == null then
          error("autopr run \(.databaseId) has status \($status | tojson), outside the run-status enum GitHub reports (\(status_enum))")
        else . end
    )
  | (map(select(.databaseId == $this_id))
    | if length == 1 then .[0]
      elif length == 0 then error("autopr run \($this_id) is not in the run list")
      else error("autopr run \($this_id) appears \(length) times in the run list") end) as $this
  | ($this.createdAt | fromdateiso8601) as $dispatched
  | [ .[]
      | if .status == "completed"
           and (.updatedAt | fromdateiso8601) < (.createdAt | fromdateiso8601)
        then error("autopr run \(.databaseId) reports completion \(.updatedAt), before its creation \(.createdAt)")
        else . end
      | (.createdAt | fromdateiso8601) as $created
      | select($created < $dispatched or ($created == $dispatched and .databaseId < $this_id))
      | select(.status != "completed" or (.updatedAt | fromdateiso8601) > $dispatched)
      | {created: $created, id: .databaseId} ]
  | if length == 0 then "run"
    else "skip \(sort_by(.created, .id) | .[0].id)" end
'
