// Query "sales" in the dataflow df_clean_sales.
// The two ids belong to one lab session. Let the editor generate the lines from Source to
// "Navigation 4" by picking Files > erp > sales, then add the steps from SalesFile onwards.
let
  Source = Lakehouse.Contents(null),
  Navigation = Source{[workspaceId = "<workspace id>"]}[Data],
  #"Navigation 1" = Navigation{[lakehouseId = "<lakehouse id>"]}[Data],
  #"Navigation 2" = #"Navigation 1"{[Id = "Files", ItemKind = "Folder"]}[Data],
  #"Navigation 3" = #"Navigation 2"{[Name = "erp"]}[Content],
  #"Navigation 4" = #"Navigation 3"{[Name = "sales"]}[Content],
  SalesFile = #"Navigation 4"{[Name = "sales_2026_09.csv"]}[Content],
  Csv = Csv.Document(SalesFile, [Delimiter = ",", Encoding = 65001, QuoteStyle = QuoteStyle.None]),
  Headers = Table.PromoteHeaders(Csv, [PromoteAllScalars = true]),
  NoBlanks = Table.SelectRows(Headers, each [order_id] <> null and [order_id] <> ""),
  Typed = Table.TransformColumnTypes(NoBlanks, {{"order_id", type text}, {"order_date", type date}, {"store", type text}, {"product_id", type text}, {"quantity", Int64.Type}, {"amount", Int64.Type}}),
  Clean = Table.SelectRows(Typed, each [store] <> "TEST-STORE" and [quantity] > 0)
in
  Clean
