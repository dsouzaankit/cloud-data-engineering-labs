-- Azure Stream Analytics: orders and revenue per city for every one-minute window
SELECT
    city,
    COUNT(*) AS orders,
    SUM(amount) AS revenue,
    System.Timestamp() AS window_end
INTO
    [city-revenue]
FROM
    [orders] TIMESTAMP BY EventEnqueuedUtcTime
GROUP BY
    city,
    TumblingWindow(minute, 1)
