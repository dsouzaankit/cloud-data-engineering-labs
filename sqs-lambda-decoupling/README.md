# SQS and Lambda decoupling

Lab: https://datavidhya.com/labs/sqs-lambda-decoupling/ (Medium, AWS). Done on 2026-12-16.

**Outcome:** all 7 stages were done in AWS and checked.

| Stage | Status | Evidence |
|---|---|---|
| 1. Sign in | Done | ap-south-1 |
| 2. Review the function | Done | `order-processor-nctJ1I`, Python 3.12 |
| 3. Dead-letter queue | Done | `orders-dlq-nctJ1I`, Standard |
| 4. Main queue | Done | `orders-queue-nctJ1I`, maximum receives 3 |
| 5. Trigger | Done | Enabled, batch size 5 |
| 6. Good orders | Done | Orders 1 and 2 both processed, one run each |
| 7. Bad order | Done | 3 failures, then moved to the dead-letter queue |

## Different from the lab
The account already had `orders-dlq` and `orders-queue`, created 2026-10-26 by an earlier session.
They were left alone, and this session's suffix was added to the new queue names.

## Bad order timeline (UTC)
The same message ID failed at 05:52:21, 05:52:51 and 05:53:21. The 30-second gap is the queue's
visibility timeout. The main queue was empty afterwards.

The dead-letter queue showed a receive count of 4: the function's 3 tries, plus 1 for polling the
message in the console.

## Files
- `input datasets/messages.jsonl`: the three test messages. The lab has no data file.
- `consumer.py`: own version of the consumer, run locally only.

## Re-run
1. Create the dead-letter queue (Standard, defaults).
2. Create the main queue with that dead-letter queue and maximum receives 3.
3. Add the main queue as an SQS trigger on the function, batch size 5, and wait for Enabled.
4. Send the two good orders and read the function's CloudWatch logs.
5. Send the bad order, wait about 2 minutes, then poll the dead-letter queue.
