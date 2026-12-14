+++
name = "base_stock"
title = "Periodic-review base-stock policy with backorders"
entry = "analytic_models.inventory:base_stock"
family = "inventory"
exactness = "exact"
assumptions = ["review every period", "order up to S each period", "fixed lead time in periods", "unmet demand backordered", "demand independent across periods", "no fixed order cost"]
outputs = ["S", "cost", "on_hand", "backorders", "p_no_stockout"]
status = "implemented"
test = "tests/test_inventory.py"
sources = ["zipkin2000"]

[params]
holding = "cost per unit on hand per period, charged at period end"
backorder = "cost per unit backordered per period, charged at period end"
period_demand = "demand in one period: scipy.stats norm or poisson"
lead_time = "periods between ordering and receiving"
+++

## Idea

Each period the inventory position is raised to S, so end-of-period net stock is S minus demand over the protection interval of lead_time + 1 periods. The cost per period is a newsvendor in that demand, and the optimal S is its fractile b / (b + h). `lead_time_demand` builds the protection-interval demand for normal and Poisson periods; `base_stock_cost(S, ...)` evaluates any S, for any protection-interval distribution.

## Use when

- Replenishment of stocked items with little ordering cost: the reference policy that more complex ones (s, S or a DynaPlex policy) must beat.
- Checking a Naga or DynaPlex inventory model before it gets order costs or lost sales.

## Avoid when

- Lost sales instead of backorders: base stock is no longer optimal and this cost is wrong.
- A fixed cost per order: use (s, S), not implemented here.
- Random lead times or crossing orders.

## Parameters

- **period_demand.** Normal or Poisson; for other families pass the protection-interval demand to `base_stock_cost` directly.

## Checking a simulation

Run the model at the S returned and compare mean end-of-period on-hand and backorders over replications. In `tests/test_inventory.py` the simulation keeps an order pipeline rather than using the inventory-position identity, so a lead-time off by one shows up.

## Pitfalls

- **Lead time off by one.** The protection interval is lead_time + 1 periods when the review happens at the start of a period and the order placed now arrives lead_time periods later. Other timing conventions shift it.
- **Holding on the end-of-period stock**, not on the average over the period.

## Sources

Zipkin (2000): base-stock policies. Not read yet. `tests/test_inventory.py` checks the normal closed form, the Poisson optimum by brute force, and a seeded simulation.
