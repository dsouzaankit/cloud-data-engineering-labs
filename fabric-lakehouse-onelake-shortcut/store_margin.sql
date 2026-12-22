-- Run on the retail_lakehouse SQL analytics endpoint
SELECT
    s.store,
    COUNT(*) AS orders,
    SUM(s.amount) AS revenue,
    SUM(s.amount - s.quantity * p.unit_cost) AS gross_margin
FROM dbo.sales_clean AS s
JOIN dbo.products AS p
    ON p.product_id = s.product_id
GROUP BY s.store
ORDER BY revenue DESC;
