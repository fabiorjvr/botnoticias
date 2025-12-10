import yfinance as yf

def test_yfinance_aapl_smoke():
    df = yf.Ticker("AAPL").history(period="1d")
    assert df is not None
    assert len(df.columns) > 0
