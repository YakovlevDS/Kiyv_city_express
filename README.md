# Kyiv City Express — розклад

PWA для Київської кільцевої електрички за схемою `schedule-lights-cities`:
`scraper.py` (GitHub Actions, кожні 15 хв) → `notices.json` + `schedule.json` → `index.html` на GitHub Pages.

- **Маршрут**: 20 станцій у порядку кільця, обидва напрямки, кількість зупинок, пересадки (М/Т).
- **Оголошення**: скасування, затримки, зміни маршруту з каналу @kyiv_city_express (точний час повідомлення).
- **Найближчі рейси**: беруться з `schedule.json`. Поки він порожній, застосунок показує посилання на офіційний сайт.

## Запуск
1. Залити файли в репозиторій (разом із прихованою папкою `.github/workflows/`).
2. Settings → Pages → Source: **GitHub Actions**.
3. Actions → Scraper and Deploy → Run workflow.

## Формат schedule.json
```json
{
  "updated": "20.12.2026",
  "trains": [
    { "code": "A01", "days": [1,2,3,4,5],
      "stops": [ {"s": "Святошин", "t": "05:31"}, {"s": "Берестейська", "t": "05:35"} ] }
  ]
}
```
`s` — назва станції як у `planner.js`, `t` — `HH:MM` за Києвом, станції в порядку руху потяга, `days` (1=пн…7=нд) необов'язково.

## Тести
`python -m unittest discover -s tests` та `node tests/planner.test.js`.
