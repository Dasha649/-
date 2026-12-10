CREATE INDEX IF NOT EXISTS idx_tx_card_date ON bank.transactions(card_id, trans_at);
CREATE INDEX IF NOT EXISTS idx_tx_merchant_date ON bank.transactions(merchant_id, trans_at);
CREATE INDEX IF NOT EXISTS idx_tx_category_date ON bank.transactions(category_id, trans_at);
CREATE INDEX IF NOT EXISTS idx_tx_date ON bank.transactions(trans_at);
CREATE INDEX IF NOT EXISTS idx_tx_amount ON bank.transactions(amount);
