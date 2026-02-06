-- This one-time script populates your PaymentLog
-- with the 5 payments that already exist in your Payments table.

INSERT INTO PaymentLog 
    (user_id, payment_amount, log_message, log_time)
SELECT 
    user_id, 
    amount, 
    'Manually backfilled payment record', 
    payment_date  -- We'll use the original payment_date as the log_time
FROM 
    Payments;

-- After running this, check the log table to see the 5 entries
SELECT * FROM PaymentLog;
