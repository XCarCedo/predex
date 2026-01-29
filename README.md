# Predex
Prediction exchange is a Polymarket like betting API written using DRF.

## Ideology
Admins create bets, users buy yes and no shares, based on the outcome and verification of admins the jackpot will be split between all users with the winning shares

## How shares work?
When admins create bets there will be a required field named Jackpot, for the bet to make sense there will be some money put on the table that the casino will pay, at the start each share will worth exactly the amount that share price is set by the admin, but as users buy shares and bet the live price is gonna change, increasing the price for shares with the side with majority of users while decreasing the price for shares with minority of users, which obviously will make the betting experience more rewarding and addicting, i put an example of how the pricing strategy will work with a testing script in the `example.py` file if you care to read.
