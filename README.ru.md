<p align="center">
  <img src="docs/readme/banner.svg" alt="Yeufonic" width="100%">
</p>

<p align="center"><b>Целые песни с редактируемой партитурой, созданные YuE2 на вашей видеокарте.</b></p>

<p align="center">
  <img src="docs/readme/chips-ru.svg" alt="песни по описанию · каверы ваших записей · инструменталы · LoRA стиля: обучите свои или импортируйте · голоса: обучите свои или импортируйте · стемы и мастеринг"><br>
  <img src="docs/readme/chip-engines-ru.svg" alt="два движка: ComfyUI или yue2.cpp"><a href="https://yeufonic.com/examples/"><img src="docs/readme/chip-examples-ru.svg" alt="примеры на yeufonic.com"></a><br>
  <a href="app/static/guides/ru-RU.md#jam"><img src="docs/readme/chip-jam-ru.svg" alt="jam: пробуйте другие стили или голоса в своём дубле и мгновенно переключайтесь"></a><a href="app/static/guides/ru-RU.md#vocal-harmony"><img src="docs/readme/chip-harmony-ru.svg" alt="гармонии: до 6 многослойных гармоний для любого дубля с вокалом"></a>
</p>

<p align="center">
  <a href="https://github.com/yeufonic/yeufonic/releases/latest"><img src="docs/readme/windows.svg" alt="Windows" height="44"></a>
  <a href="https://yeufonic.com/macos/"><img src="docs/readme/macos.svg" alt="macOS" height="44"></a>
  <a href="#быстрый-старт-с-docker"><img src="docs/readme/docker.svg" alt="Docker" height="44"></a>
  <a href="https://yeufonic.com"><img src="docs/readme/website.svg" alt="yeufonic.com" height="44"></a>
</p>

<p align="center">
  <a href="https://github.com/yeufonic/yeufonic/releases/latest"><img src="https://img.shields.io/github/v/release/yeufonic/yeufonic?style=flat-square&label=%D0%B2%D0%B5%D1%80%D1%81%D0%B8%D1%8F&labelColor=17121f&color=7b5cff" alt="версия"></a>
  <a href="https://github.com/yeufonic/yeufonic/releases"><img src="https://img.shields.io/github/downloads/yeufonic/yeufonic/total?style=flat-square&label=%D0%B7%D0%B0%D0%B3%D1%80%D1%83%D0%B7%D0%BA%D0%B8&labelColor=17121f&color=b04dff" alt="загрузки"></a>
  <a href="https://github.com/yeufonic/yeufonic/stargazers"><img src="https://img.shields.io/github/stars/yeufonic/yeufonic?style=flat-square&label=%D0%B7%D0%B2%D1%91%D0%B7%D0%B4%D1%8B&labelColor=17121f&color=d94dc4" alt="звёзды"></a>
  <a href="https://github.com/yeufonic/yeufonic/commits/main"><img src="https://img.shields.io/github/last-commit/yeufonic/yeufonic?style=flat-square&label=%D0%BF%D0%BE%D1%81%D0%BB%D0%B5%D0%B4%D0%BD%D0%B8%D0%B9%20%D0%BA%D0%BE%D0%BC%D0%BC%D0%B8%D1%82&labelColor=17121f&color=ff4d94" alt="последний коммит"></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/%D0%BB%D0%B8%D1%86%D0%B5%D0%BD%D0%B7%D0%B8%D1%8F-%D0%BB%D0%B8%D1%87%D0%BD%D0%B0%D1%8F%2C%20%D0%BD%D0%B5%D0%BA%D0%BE%D0%BC%D0%BC%D0%B5%D1%80%D1%87%D0%B5%D1%81%D0%BA%D0%B0%D1%8F-fb923c?style=flat-square&labelColor=17121f" alt="лицензия: личная, некоммерческая"></a>
</p>

<p align="center"><a href="README.md">English</a> · <a href="README.de.md">Deutsch</a> · <a href="README.es.md">Español</a> · <a href="README.fr.md">Français</a> · <a href="README.it.md">Italiano</a> · <a href="README.nl.md">Nederlands</a> · <a href="README.pt.md">Português</a> · <b>Русский</b> · <a href="README.ja.md">日本語</a> · <a href="README.ko.md">한국어</a> · <a href="README.zh-CN.md">简体中文</a> · <a href="README.zh-TW.md">繁體中文</a></p>

---

> Эта страница переведена автоматически и короче [README на английском](README.md), где есть все подробности. Полное руководство на русском есть в приложении (Справка) и здесь: **[руководство на русском](app/static/guides/ru-RU.md)**.

Веб-интерфейс для [YuE2](https://github.com/multimodal-art-projection/YuE), открытой музыкальной модели. Напишите песню по описанию или сделайте кавер собственной записи. Обучите локальную LoRA на подборке музыки. В обоих случаях редактируйте партитуру, а затем разделите результат на стемы.

## Что он умеет

- **Песня по описанию:** напишите план партитуры по стилю и тексту, отредактируйте и отрендерите.
- **Выбор движка:** ComfyUI с узлами YuE2 или yue2.cpp (GGUF) для видеокарт поменьше.
- **Кавер записи:** транскрибируйте свою песню, измените мелодию и аккорды, отрендерите новую версию. Или сделать кавер на собственный дубль, с партитурой и словами.
- **Инструменталы:** соберите структуру по частям или сыграйте партитуру записи.
- **Запись мелодии:** спойте, напойте или сыграйте её и превратите несколько тактов в целую песню.
- **Импорт MIDI** для каверов и инструменталов, с пианороллом и звуками SF2.
- **LoRA стиля:** используйте опубликованные или, с движком ComfyUI, обучите свои на папке с песнями.
- **Записанные голоса:** обучите голос на своём пении и пусть любой дубль поётся им.
- **Jam:** пробуйте другие дубли готовой песни, не останавливая музыку: меняйте звук, настроение, темп или голос и делайте короткие проходы, которые сохраняют мелодию и аккорды. См. **[Jam](app/static/guides/ru-RU.md#jam)**.
- **Вокальная гармония:** голоса гармонии в выбранных частях, спетые собственным голосом дубля, вплоть до слов, которые поёт каждый голос. См. **[Вокальная гармония](app/static/guides/ru-RU.md#vocal-harmony)**.
- **Тексты и дуэты:** набросайте текст по одной фразе или распознайте его из записи; строки для мужчины, женщины или обоих.
- **Винтажная мастеринговая стойка и 3D Space:** эквалайзер, компрессор и лимитер в реальном времени; объёмный звук в наушниках и 5.1.
- **Стемы и DAW:** разделите дубль на дорожки или сохраните его zip-архивом с аудио, стемами, MIDI и партитурой.
- **Библиотека:** пространства, звёзды, заметки и файлы дублей, которыми можно поделиться вместе с записью.
- **Обложки к песням** с локальными моделями или своей внешней LLM и **MCP-сервер** для ИИ-агентов.
- **Панель дубля и редактор:** левая панель показывает, как был сделан выбранный дубль, а большое окно, в три колонки или по шагам, — место, где дубли создаются и меняются.
- **Пятнадцать языков:** приложение и руководство в машинном переводе.
- **Примеры LoRA и песен**, сделанные в Yeufonic: **[примеры](https://yeufonic.com/examples/)**.

[![Jam](docs/screenshots/jam.png)](https://raw.githubusercontent.com/yeufonic/yeufonic/main/docs/screenshots/full/jam.png)

[![Вокальная гармония на выбранных словах](docs/screenshots/harmony-words.png)](https://raw.githubusercontent.com/yeufonic/yeufonic/main/docs/screenshots/full/harmony-words.png)

Всё работает на одном компьютере, в двух частях: приложение и движок. Без облака и учётных записей; внешняя LLM для текстов необязательна.

## Требования

- Рекомендуется видеокарта NVIDIA с 12 ГБ видеопамяти или больше и 16 ГБ ОЗУ. Карту на 8 ГБ стоит попробовать; для карт поменьше есть модель INT8 или движок yue2.cpp.
- Для локального обучения LoRA на практике нужны 16 ГБ видеопамяти и 32 ГБ ОЗУ (8 ГБ видеопамяти с моделью INT8).
- Около 30 ГБ свободного места на диске, больше по мере роста библиотеки.
- Mac на Apple silicon умеет всё, включая обучение LoRA, но заметно медленнее видеокарты NVIDIA: см. **[yeufonic.com/macos](https://yeufonic.com/macos/)**.
- **Нативный Linux:** Установите Yeufonic без Docker. См. **[Нативный Linux](app/static/guides/ru-RU.md#native-linux)**.
- **Docker (Linux и Windows WSL2):** Установите и запустите Yeufonic в Docker. См. **[Быстрый старт с Docker](#быстрый-старт-с-docker)** и [README на английском](README.md#quick-start).

## В Windows, без Docker

Небольшой установщик настраивает Yeufonic напрямую в Windows, без Docker, без WSL и без прав администратора. Скачайте его из **[последней версии](https://github.com/yeufonic/yeufonic/releases/latest)** и запустите: он проверит компьютер, прежде чем скачать около 27 ГБ, в основном модели. Более новый установщик обновляет существующую установку. Windows 10 22H2 или Windows 11 (64 бит), видеокарта NVIDIA RTX 30-й серии или новее.

## Быстрый старт с Docker

В Linux или в Windows с WSL2, с Docker и NVIDIA Container Toolkit:

```sh
git clone https://github.com/yeufonic/yeufonic.git
cd yeufonic
sh scripts/fetch-models.sh          # около 19 ГБ, заодно создаёт папки
docker compose up -d --build
```

Затем откройте <http://localhost:8090>. Параметры (модель поменьше, yue2.cpp, модели для обложек, включая FIBO 2.0, LoRA стиля) описаны в [README на английском](README.md#quick-start).

## В Linux, без Docker

На компьютере с Linux и видеокартой NVIDIA Yeufonic также можно установить напрямую без Docker (с ComfyUI или yue2.cpp): см. **[linux/README.md](linux/README.md)**.

## Ещё

- **[Полное руководство на русском](app/static/guides/ru-RU.md)**, а также в приложении, в разделе «Справка».
- **[Примеры песен и LoRA](https://yeufonic.com/examples/)**, сделанные в Yeufonic.
- Ошибки и пожелания: [GitHub Issues](https://github.com/yeufonic/yeufonic/issues) (лучше на английском).

## Лицензия

Yeufonic распространяется по лицензии для личного некоммерческого использования: см. [LICENSE](LICENSE). У моделей, LoRA и других компонентов свои лицензии; они перечислены в [README на английском](README.md#credits).
