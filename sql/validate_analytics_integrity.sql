SELECT
    COUNT(*) FILTER (
        WHERE c.customer_id IS NULL
    ) AS missing_customers,

    COUNT(*) FILTER (
        WHERE p.product_id IS NULL
    ) AS missing_products,

    COUNT(*) FILTER (
        WHERE sr.rep_id IS NULL
    ) AS missing_reps,

    COUNT(*) FILTER (
        WHERE r.region_id IS NULL
    ) AS missing_regions,

    COUNT(*) FILTER (
        WHERE c.customer_id IS NOT NULL
        AND (
            sa.segment IS DISTINCT FROM c.segment
            OR sa.region_id IS DISTINCT FROM c.region_id
            OR sa.join_date IS DISTINCT FROM c.join_date
            OR sa.status IS DISTINCT FROM c.status
        )
    ) AS customer_mismatches,

    COUNT(*) FILTER (
        WHERE p.product_id IS NOT NULL
        AND sa.category IS DISTINCT FROM p.category
    ) AS product_mismatches,

    COUNT(*) FILTER (
        WHERE sr.rep_id IS NOT NULL
        AND (
            sa.rep_region_id IS DISTINCT FROM sr.region_id
            OR sa.hire_date IS DISTINCT FROM sr.hire_date
        )
    ) AS rep_mismatches,

    COUNT(*) FILTER (
        WHERE r.region_id IS NOT NULL
        AND sa.region_name IS DISTINCT FROM r.region_name
    ) AS region_mismatches

FROM sales_analytics sa

LEFT JOIN customers c
    ON sa.customer_id = c.customer_id

LEFT JOIN products p
    ON sa.product_id = p.product_id

LEFT JOIN sales_reps sr
    ON sa.rep_id = sr.rep_id

LEFT JOIN regions r
    ON sa.region_id = r.region_id;
