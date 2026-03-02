CREATE DATABASE credit_card_data;
USE credit_card_data;

CREATE TABLE transactions (
    Time INT,
    V1 FLOAT, V2 FLOAT, V3 FLOAT, V4 FLOAT, V5 FLOAT, 
    V6 FLOAT, V7 FLOAT, V8 FLOAT, V9 FLOAT, V10 FLOAT, 
    V11 FLOAT, V12 FLOAT, V13 FLOAT, V14 FLOAT, V15 FLOAT, 
    V16 FLOAT, V17 FLOAT, V18 FLOAT, V19 FLOAT, V20 FLOAT, 
    V21 FLOAT, V22 FLOAT, V23 FLOAT, V24 FLOAT, V25 FLOAT, 
    V26 FLOAT, V27 FLOAT, V28 FLOAT,
    Amount FLOAT,
    Class INT
);


LOAD DATA INFILE 'D:/elite internship projects/credit card froud & risk project/creditcard.csv' 
INTO TABLE transactions 
FIELDS TERMINATED BY ',' 
ENCLOSED BY '"'
LINES TERMINATED BY '\n'
IGNORE 1 ROWS; -- This skips the header (Time, V1, V2...)

select * FROM transactions;
-- data cleaning --
select
count(*) as total_rows,
sum(case when time is null then 1 else 0 end) as null_time,
sum(case when amount is null then 1 else 0 end) as null_amount,
sum(case when class is null then 1 else 0 end) as null_class
from transactions;

-- checking the negative amount--
select count(*) as negative_amounts
from transactions
where amount<0;

-- checking duplicates rows --
select count(*) - count(distinct
time, v1, v2, v3, v4, v5, v6, v7, v8, v9, v10, v11, v12, v13, v14, v15, v16, v17, v18, v19, v20,
v21, v22, v23, v24, v25, v26, v27, v28, amount, class) as true_duplicates from transactions;

-- amount profiling--
select 
count(*) as total_transactions,
round(avg(amount),2) as std_dev_amount,
min(amount) as min_amount,
max(amount) as max_amount
from transactions;

/* Q.1 1.	What are typical transaction patterns (amount, time) for non-fraud vs fraud?
compare basic statistics */
select 
class, 
count(*) as transaction,
round(avg(amount),2) as avg_amount,
round(stddev(amount),2) as std_dev_amount,
min(amount) as min_amount,
max(amount) as max_amount
from transactions
group by class;

-- fraud rate by amount bucket--
SELECT 
    CASE
        WHEN amount < 5 THEN '0-5'
        WHEN amount < 20 THEN '5-20'
        WHEN amount < 100 THEN '20-100'
        WHEN amount < 500 THEN '100-500'
        ELSE '500+'
    END AS amount_bucket,
    COUNT(*) AS total_transactions,
    SUM(class) AS fraud_count,
    ROUND(100 * SUM(class) / COUNT(*), 4) AS fraud_percentage,
    1 AS sort_order
FROM transactions
GROUP BY amount_bucket, sort_order  -- Added sort_order here

UNION ALL 

SELECT 
    'total' AS amount_bucket,
    COUNT(*) AS total_transactions,
    SUM(class) AS fraud_count,
    ROUND(100 * SUM(class) / COUNT(*), 4) AS fraud_percentage,
    2 AS sort_order
FROM transactions
ORDER BY sort_order, fraud_count DESC;

/* Q.2 	How imbalanced is the dataset and what does this mean for monitoring?*/

select class,
count(*) as total_tracsactions,
round(100 * count(*) / (select count(*) from transactions),4) as percentage
from transactions
group by class;

select count(*) as total_transactions,
sum(class) as total_fraud,
round(100 * sum(class) / count(*), 4) as fraud_rate_percentage
from transactions;


-- Q.3.	Are there transaction ranges or time windows with higher fraud ratios?
-- fraud rate by hour
select
floor(time/3600) as hour_bucket,
count(*) as total_transactions,
sum(class) as fraud_count,
round(100 * sum(class)/count(*), 4) as fraud_percentage
from transactions
group by hour_bucket
order by fraud_percentage desc;

-- Q.4	How can risk thresholds or rules be proposed from the data?
-- create risk flag rule
-- rule 1 high amount risk 
select *, 
case
when amount >=500 then 'high_risk_amount'
else 'normal'
end as amount_risk_flag
from transactions;

-- rule 2 high risk time window --
select*,
case
when floor(time/3600) in (26, 28, 2) then 'high_risk_time'
else 'normal'
end as time_risk_flag
from transactions;

-- rule 3 combined risk score--
-- transaction evaluation based on risk flags --
SELECT risk_flag,
    COUNT(*) AS transactions,
    SUM(class) AS fraud_count,
    ROUND(100 * SUM(class) / COUNT(*), 4) AS fraud_percentage
FROM (
    SELECT *,
    CASE 
        WHEN amount >= 500
        OR FLOOR(time/3600) IN (2, 26, 28) -- Hours 2, 26 (2 AM Day 2), and 28 (4 AM Day 2)
        OR amount < 5
        THEN 'flag_for_review'
        else 'normal'
    END AS risk_flag
    FROM transactions
) t
GROUP BY risk_flag; -- Fixed the spelling here



