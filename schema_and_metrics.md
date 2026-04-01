# Transactions Dataset Schema

## Table: transactions
This table contains payment transaction records for customers across regions and products.

### Grain
One row = one transaction.

### Columns
- transaction_id: unique transaction identifier
- transaction_date: date of the transaction
- customer_id: unique customer ID
- customer_name: customer name
- product: product purchased
- region: geographic region
- amount: transaction amount in USD
- currency: transaction currency
- status: transaction result (success, failed, refunded)
- payment_method: payment channel used

## Business Definitions
- Revenue = sum of amount where status = success
- Failed Transaction Count = count of rows where status = failed
- Refund Count = count of rows where status = refunded
- Success Rate = success transactions / total transactions

## Example Questions
- What is total revenue by month?
- Which region has the highest failed transaction count?
- What are the top 5 customers by revenue?
- What is the refund rate by product?

## Data Quality Rules
- transaction_id should be unique
- amount should be positive
- status should only be success, failed, or refunded
- transaction_date must not be empty