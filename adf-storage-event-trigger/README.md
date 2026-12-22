# Start a Data Factory pipeline when a file lands

Lab: https://datavidhya.com/labs/adf-storage-event-trigger/ (Medium, Azure). Done on 2026-12-16.

**Outcome:** 8 of 8 stages, nothing blocked. Files were uploaded in a different way than the lab describes (see below).

## How it works
Azure Storage announces each new file through Event Grid. The trigger listens for files in
`landing/orders/` ending in `.csv` and passes the file's name to the pipeline, which writes a Parquet
copy with the same name to `curated/orders/`. The factory signs in with its managed identity.

## Results
| File | What happened | Read | Rows copied | Parquet size |
|---|---|---|---|---|
| `orders_2026-09-21.csv` | Run by hand with Debug, before the trigger existed | 363 bytes | 5 | 1,865 bytes |
| `orders_2026-09-22.csv` | Trigger started the pipeline by itself | 310 bytes | 4 | 1,804 bytes |
| `readme.txt` | Ignored: no trigger run after more than a minute | - | - | - |

- The pipeline started about 4 seconds after the second file landed (11:57:08 to 11:57:12 UTC).
- Event Grid showed 3 events published and 1 delivered. The other two were the Parquet output and
  `readme.txt`.
- Stopping the trigger and publishing removed the Event Grid subscription that Data Factory had made.

## Difference from the lab
The lab uploads files with the portal's Upload button, which opens a file dialog. Here a small helper
pipeline wrote them with a Web activity (a storage `PUT` using the factory's managed identity). Storage
raised the same `BlobCreated` event.

## Files
- `input datasets/`: the three files, typed in from the lab text. Storage received the same number of
  bytes as the local order files.
- `data factory/`: pipeline, both datasets, trigger and the upload helper. Replace the `<...>`
  placeholders. The helper was called `pipeline1` in the lab and is shown as last used, for `readme.txt`.

## Re-run
1. Create the linked service `ls_datalake` (Data Lake Gen2, system-assigned managed identity) and test it.
2. Create the datasets and pipeline, pasting each definition with the `{}` button.
3. Upload the first file to `landing/orders/` and Debug the pipeline.
4. Add the trigger and click Publish all. It does nothing until published, and publishing needs
   permission to create Event Grid subscriptions.
5. Upload the second file and `readme.txt`, then check Monitor > Trigger runs.

## Worth remembering
- Files already in the folder never start the trigger, and files that arrive while it is stopped are
  missed. A real setup needs a catch-up job.
- Never write output to the watched folder with a matching name, or each run starts another.
