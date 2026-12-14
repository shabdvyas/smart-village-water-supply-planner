#!/usr/bin/env python3
"""Smart Village Water Supply Planner."""
import math
from dataclasses import dataclass

@dataclass
class Village:
    name:str; population:int; households:int; growth_rate:float=0.015
    lpcd:float=55.0  # litres per capita per day (rural norm)
    source_yield_litres_day:float=200000; distance_km:float=2.5; head_m:float=30

def plan(v, years=15):
    future_pop=int(v.population*(1+v.growth_rate)**years)
    demand_now=v.population*v.lpcd
    demand_future=future_pop*v.lpcd
    # peak factor 1.8 for hourly peaks, storage = 1/3 daily demand
    storage=demand_future/3
    tank_kL=math.ceil(storage/1000/10)*10
    # pump: lift demand_future over 8 pumping hours
    flow_m3s=(demand_future/1000)/(8*3600)
    power_kw=1000*9.81*flow_m3s*v.head_m/1000/0.65  # rho g Q H / efficiency
    pipe_mm=math.ceil(math.sqrt(4*flow_m3s/(math.pi*1.0))*1000/10)*10  # velocity 1 m/s
    pipe_cost=v.distance_km*1000*(180+pipe_mm*2.2)  # rough INR per metre by dia
    tank_cost=tank_kL*1000*12
    pump_cost=max(25000,power_kw*18000)
    total=pipe_cost+tank_cost+pump_cost
    deficit=max(0,demand_future-v.source_yield_litres_day)
    return locals()

def report(v):
    p=plan(v)
    print(f"=== {v.name} ===")
    print(f"Population now {v.population:,} -> in 15 yrs {p['future_pop']:,}")
    print(f"Daily demand now {p['demand_now']:,.0f} L, future {p['demand_future']:,.0f} L")
    print(f"Recommended storage tank: {p['tank_kL']} kL")
    print(f"Pump: {p['power_kw']:.1f} kW ({p['power_kw']*1.34:.1f} HP), 8 hrs/day, head {v.head_m} m")
    print(f"Pipeline: {p['pipe_mm']} mm dia x {v.distance_km} km")
    print(f"Source yield {v.source_yield_litres_day:,.0f} L/day -> deficit {p['deficit']:,.0f} L/day"
          + ("  WARNING: add second source / rainwater harvesting" if p['deficit'] else "  OK"))
    print(f"Estimated cost: pipe Rs{p['pipe_cost']:,.0f} + tank Rs{p['tank_cost']:,.0f} + pump Rs{p['pump_cost']:,.0f} = Rs{p['total']:,.0f}")
    print(f"Cost per household: Rs{p['total']/v.households:,.0f}\n")

def demo():
    report(Village("Khadagda",3200,640,source_yield_litres_day=220000,distance_km=2.5,head_m=35))
    report(Village("Rampur",8500,1700,lpcd=70,source_yield_litres_day=400000,distance_km=5,head_m=50))

if __name__=="__main__": demo()
