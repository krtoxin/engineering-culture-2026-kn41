# Журнал рев'ю

## ЛР3

Таблицю ротації на момент рев'ю ще не опублікували, тому за правилом умови взяла обидва запасні PR курсу.

- https://github.com/LyahovchukSergiy/engineering-culture-2026-template/pull/3
  Запасний PR курсу. Найважливіше: зріз `items[offset:limit]` ламає всі сторінки, крім першої, а тест цього не ловить, бо перевіряє лише `total >= 0`.
- https://github.com/LyahovchukSergiy/engineering-culture-2026-template/pull/4
  Запасний PR курсу. Найважливіше: PATCH на неіснуючий id створює запис, не зсуваючи `_next_id`, і наступний POST його перезаписує; ще `created_at` губиться через `datetime.now(UTC)` у значенні за замовчуванням.
