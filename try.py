from src.api.yahoo_client import YahooClient
from src.normalization.normalizer import FinancialNormalizer
from src.models.assumptions import Assumptions
from src.valuation.rd_converter import RDConverter
from src.valuation.cost_of_capital import CostOfCapitalCalculator
from src.valuation.forecast_engine import ForecastEngine
from src.valuation.dcf_engine import DCFValuationEngine
from src.report.report_generator import ReportGenerator

def main():

    ticker = "ADBE"

    #===============================================
    # Fetch and Normalize Financial Data
    #===============================================

    client = YahooClient()
    raw_data = client.get_financial_data(ticker)

    
    normalizer = FinancialNormalizer()
    latest_data = normalizer.normalize(raw_data,period="annual",output="latest")
    historical_data = normalizer.normalize(raw_data,period="annual",output="historical")
    ttm_data = normalizer.normalize(raw_data,period="quarterly",output="ttm")
    #period options: "annual", "quarterly"
    #output options: "latest", "historical", "ttm"
    print(historical_data.net_income)
    print(ttm_data.net_income)

if __name__ == "__main__":
    main()
