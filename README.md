# Pump.fun 6h Paper Sprint — Selective Momentum Bot

A paper-trading bot that refuses to buy at creation. A coin must first prove
strangers are buying it — at least 1.2 SOL of real quote reserves and eight
trades — while it is still early on the curve. Stakes are small and fixed,
positions are capped, and every position carries exits decided in advance:
take profit near +90%, stop near −40%, a trailing exit for winners that give
back their run, and a time stop for coins that go nowhere.

[![make.fun · u-bryanphan-pump-fun-6h-paper-sprint-free-entry-e919cc81](https://make.fun/badge/u-bryanphan-pump-fun-6h-paper-sprint-free-entry-e919cc81.svg)](https://make.fun/bounty/u-bryanphan-pump-fun-6h-paper-sprint-free-entry-e919cc81?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-pump-fun-6h-paper-sprint-free-entry-e919cc81)
[![rank](https://make.fun/badge/u-bryanphan-pump-fun-6h-paper-sprint-free-entry-e919cc81/feifei123111/micros27-pump-sprint/rank.svg)](https://make.fun/bounty/u-bryanphan-pump-fun-6h-paper-sprint-free-entry-e919cc81/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-pump-fun-6h-paper-sprint-free-entry-e919cc81)
[![reward](https://make.fun/badge/u-bryanphan-pump-fun-6h-paper-sprint-free-entry-e919cc81/feifei123111/micros27-pump-sprint/reward.svg)](https://make.fun/bounty/u-bryanphan-pump-fun-6h-paper-sprint-free-entry-e919cc81?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-pump-fun-6h-paper-sprint-free-entry-e919cc81)

The design follows hard lessons from earlier sprints: development-window
profits do not transfer to the live window, so the edge has to come from
selection and guardrails rather than curve-fitting. `main.py` holds the
strategy; `vendor/makefun_bot.py` is the kit's Python SDK.
