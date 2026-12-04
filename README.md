# Ботаника — сайт ресторана

Статичный многостраничный сайт: 14 страниц + 404, SEO-разметка (Schema.org Restaurant / Menu / FAQ / BreadcrumbList), sitemap.xml, robots.txt.

## Как поменять контент
Все тексты, меню, цены, фото и FAQ — в `content.py`. Шаблонные места помечены `⟨Пример⟩`.
Фото: положите файл в `media/` и укажите путь в словаре `IMG`. Видео для страницы: добавьте `video='media/....mp4'`.

## Сборка
    python3 build.py            # dist/ — для публикации
    python3 build.py --preview  # preview/ — открыть index.html без сервера

## Публикация
GitHub Pages собирает сайт сам при каждом push в `main` (`.github/workflows/pages.yml`).
Settings → Pages → Source: GitHub Actions. Для домена botanica.moscow — Settings → Pages → Custom domain.
