# Count orders per city every minute with Event Hubs and Stream Analytics

Lab: https://datavidhya.com/labs/event-hubs-stream-analytics-realtime/ (Medium, Azure). Done on 2026-12-16.

**Outcome:** 10 of 10 stages, nothing blocked or substituted.

## How it works
Orders are sent to the event hub `orders`. A Stream Analytics job reads them, groups them by city into
one-minute windows, and writes one JSON line per city to the Data Lake container `realtime`. The job
signs in to both sides with its managed identity, so no keys are stored.

## Results
| Check | City | Orders | Revenue |
|---|---|---|---|
| Test query on batch 1 | Pune | 3 | 10,618 |
| | Mumbai | 3 | 4,797 |
| | Delhi | 2 | 648 |
| Live output for batch 2 | Chennai | 2 | 2,898 |
| | Mumbai | 2 | 2,598 |
| | Delhi | 1 | 1,799 |

- Both sets equal the totals worked out from the local input files.
- Batch 2 arrived at 13:39:33 UTC. Its window closed at 13:40:00 and the file was written at 13:40:07,
  in `city-revenue/2026/12/16/13/`. The hour in the folder name is UTC.
- The broken event raised one `InputDeserializerError.InvalidData` warning. The job kept running.
- While the job ran, the portal locked the query against edits. The job was stopped at the end.

## Files
- `city_revenue_query.sql`: the query. The run used the same text with different line breaks.
- `input datasets/`: both batches and the broken event, typed in from the lab text.
- `output/city_revenue_window_1340utc.json`: the live result, retyped from the portal. Its size matches
  the original (271 bytes).

## Settings used
| Part | Settings |
|---|---|
| Input `orders` | Consumer group `stream-analytics`, managed identity, JSON |
| Output `city-revenue` | Container `realtime`, managed identity, JSON line separated, append |
| Output path | `city-revenue/{date}/{time}`, date `YYYY/MM/DD`, time `HH` |
| Job | 1/3 streaming unit, output start time "Now" |

## Re-run
1. Send `batch_1.json` from the hub's Data Explorer (Send events, custom payload, JSON).
2. Add the input and output with the settings above; each runs a connection test.
3. Paste the query, click Test query, compare with the table, then save.
4. Start the job and wait for Running before sending `batch_2.json`.
5. Wait for the minute to end, then open the file in the `realtime` container.
6. Send `malformed_event.txt`, removing any closing brace the editor adds, and look under
   Overview > Monitoring for the warning.
7. Stop the job. It is billed while it runs, even with no events.

## Worth remembering
- Data Explorer sends the whole box as one event. Stream Analytics splits a JSON array into rows, so the
  hub counted 3 events while the job counted 13 orders.
- Starting with "Now" gives no output for earlier events. Batch 1 appears only in the test query.
- An event that can't be read is dropped with a warning, so watch that warning in a real pipeline.
- Give each reader its own consumer group, so readers don't compete for the same partitions.
