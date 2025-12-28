import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import requests  # For Groww/Zerodha API

class FundManagerPortfolio:
    def __init__(self):
        # YOUR TARGET ALLOCATION (70% Equity)
        self.target_allocation = {
            'Nippon_Large': 0.25,      # 25%
            'PP_Flexi': 0.20,          # 20%
            'Quant_Small': 0.25,       # 25%
            'Nippon_Gold': 0.10,       # 10%
            'ICICI_Bond': 0.20         # 20%
        }
        
        # TAX HARVEST LIMIT (FY 2025-26)
        self.LTCG_LIMIT = 125000  # ₹1.25L per FY
        
        # REBALANCE THRESHOLD
        self.REBALANCE_THRESHOLD = 0.10  # 10% deviation
        
    def get_current_holdings(self):
        """API call to Groww/Zerodha - SIMULATED"""
        return {
            'Nippon_Large': {'units': 2500, 'nav': 100, 'value': 250000},
            'PP_Flexi': {'units': 1000, 'nav': 200, 'value': 200000},
            'Quant_Small': {'units': 1250, 'nav': 200, 'value': 250000},
            'Nippon_Gold': {'units': 500, 'nav': 200, 'value': 100000},
            'ICICI_Bond': {'units': 1000, 'nav': 200, 'value': 200000}
        }
    
    def calculate_deviation(self):
        """Core: Check allocation drift"""
        holdings = self.get_current_holdings()
        total_value = sum([h['value'] for h in holdings.values()])
        
        current_alloc = {}
        for fund, data in holdings.items():
            current_alloc[fund] = data['value'] / total_value
        
        df = pd.DataFrame({
            'Target': list(self.target_allocation.values()),
            'Current': list(current_alloc.values()),
            'Deviation': np.abs(np.array(list(current_alloc.values())) - 
                              np.array(list(self.target_allocation.values())))
        }, index=self.target_allocation.keys())
        
        df['Action'] = df['Deviation'].apply(
            lambda x: 'REBALANCE' if x > self.REBALANCE_THRESHOLD else 'HOLD'
        )
        return df
    
    def tax_harvest_plan(self, holdings):
        """LTCG Harvest: Book ₹1.25L gains tax-free"""
        harvest_plan = {}
        total_harvest = 0
        
        for fund, data in holdings.items():
            # Assume 20% avg gain since purchase
            unrealized_gain = data['value'] * 0.20
            harvest_amount = min(unrealized_gain, self.LTCG_LIMIT - total_harvest)
            
            if harvest_amount > 0:
                units_to_sell = harvest_amount / data['nav']
                harvest_plan[fund] = {
                    'units_sell': units_to_sell,
                    'gain_booked': harvest_amount,
                    'tax_saved': 0  # 12.5% LTCG tax-free up to ₹1.25L
                }
                total_harvest += harvest_amount
        
        return harvest_plan
    
    def generate_monthly_report(self):
        """Monthly execution dashboard"""
        df_alloc = self.calculate_deviation()
        holdings = self.get_current_holdings()
        tax_plan = self.tax_harvest_plan(holdings)
        
        print("=== FUND MANAGER DASHBOARD ===")
        print(f"Date: {datetime.now().strftime('%Y-%m-%d')}")
        print(f"Total Portfolio: ₹{sum(h['value'] for h in holdings.values()):,.0f}")
        
        print("\n1. ALLOCATION DRIFT:")
        print(df_alloc.round(3))
        
        print("\n2. REBALANCE ORDERS:")
        rebalance = df_alloc[df_alloc['Action'] == 'REBALANCE']
        if not rebalance.empty:
            print(rebalance[['Deviation', 'Action']])
        else:
            print("All within 10% - No rebalance needed")
        
        print("\n3. TAX HARVEST (Execute by Mar 31):")
        total_tax_saved = sum([p['gain_booked'] * 0.125 for p in tax_plan.values()])
        print(f"Total gains to harvest: ₹{sum([p['gain_booked'] for p in tax_plan.values()]):,.0f}")
        print(f"Tax saved: ₹{total_tax_saved:,.0f}")
        
        for fund, plan in tax_plan.items():
            if plan['gain_booked'] > 0:
                print(f"  {fund}: Sell {plan['units_sell']:.0f} units")
        
        return df_alloc, tax_plan

portfolio = FundManagerPortfolio()
df, tax_plan = portfolio.generate_monthly_report()
