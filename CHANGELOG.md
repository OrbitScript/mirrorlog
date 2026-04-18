# Changelog

## [1.0.0] - 2026-04-18

### Added
- `@mirror` decorator — gives any function a self-narrating voice
- 4 personalities: `default`, `sarcastic`, `zen`, `robot`
- Input observations: empty strings, ALL CAPS, NaN, None, huge lists
- Boredom detection: repeated identical arguments
- Personal best tracking: functions celebrate their fastest runs
- Anomaly alerts: warns when a run is 3× slower than average
- Error narration: crashes are announced with timing
- `mirrorlog.report()` — full runtime stats for all mirrored functions
- `mirrorlog.stats(func)` — returns dict of function metrics
- `mirrorlog.reset()` — clears all stats
- Thread-safe global registry
- Zero external dependencies
