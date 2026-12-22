"""Own version of the lab's queue consumer. The lab supplies its function ready-made;
this copy was only run locally (python consumer.py), never deployed to AWS."""
import json
import logging
from pathlib import Path

log = logging.getLogger()
log.setLevel(logging.INFO)


def handler(event, context=None):
    """Process an SQS batch. Raising makes SQS redeliver the whole batch."""
    records = event.get("Records", [])
    log.info("Batch of %d", len(records))
    for record in records:
        if "POISON" in record["body"].upper():
            log.error("Rejecting %s", record["messageId"])
            raise ValueError(f"bad order: {record['body']}")
        log.info("Processed %s: %s", record["messageId"], json.loads(record["body"]))
    return {"processed": len(records)}


if __name__ == "__main__":
    logging.basicConfig(format="%(levelname)s %(message)s")
    source = Path(__file__).parent / "input datasets" / "messages.jsonl"
    for n, body in enumerate(source.read_text().splitlines(), 1):
        try:
            print(handler({"Records": [{"messageId": f"local-{n}", "body": body}]}))
        except ValueError as err:
            print("failed:", err)
