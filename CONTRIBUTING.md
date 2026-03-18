# Contributing

Спасибо за интерес к проекту!

## Как внести вклад

1. **Fork** репозитория
2. Создай ветку: `git checkout -b feature/my-feature`
3. Внеси изменения и закоммить: `git commit -m "Add my feature"`
4. Push в свой fork: `git push origin feature/my-feature`
5. Открой **Pull Request**

## Стиль кода

- Соблюдай PEP 8 (проверяется через flake8 в CI)
- Добавляй docstring к новым функциям
- Пиши понятные commit-сообщения

## Запуск линтера локально

```bash
pip install flake8
flake8 bot.py --max-line-length=100
```

## Идеи для улучшения

- Поддержка голосовых сообщений (Whisper API)
- Персистентная история (SQLite / Redis)
- Инлайн-режим
- Поддержка изображений (Vision API)
- Rate limiting на пользователя
