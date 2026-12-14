# GitHub с нуля: что делать команде (Windows, PowerShell)

Интерфейс GitHub иногда меняется, названия кнопок могут чуть отличаться.

## 0. Один раз на каждом компьютере
1. Установить Git: https://git-scm.com/download/win (все параметры по умолчанию). Перезапустить PowerShell.
2. Представиться (имя должно быть узнаваемым, оно попадёт в Appendix B):
   ```
   git config --global user.name "Имя Фамилия"
   git config --global user.email "почта-от-аккаунта-github@example.com"
   git config --global init.defaultBranch main
   ```
3. Проверка: `git --version`.

## 1. Аккаунт и репозиторий (делает один человек, например A)
1. Зарегистрироваться на github.com (если нет аккаунта).
2. Нажать **New repository**: имя, например `dlc-a1-semey`, видимость **Private**. Галочки README, .gitignore и license **не ставить** (они уже есть в папке).
3. Settings -> Collaborators -> Add people: добавить B и C по логину. Они принимают приглашение по почте.

## 2. Первая загрузка папки (делает A)
Папка `DLC_A1_repo_partA_fixed` уже содержит `.gitignore`, который не пропустит данные и тяжёлые файлы.
```
cd C:\Users\User\Downloads\DLC_A1_repo_partA_fixed
git init
git add .
git status
```
Перед коммитом проверь `git status`: в списке НЕ должно быть `data/*.csv`, `artifacts/data_splits.npz`. Манифест `artifacts/split_manifest.csv.gz` (30 МБ) должен быть в списке.
```
git commit -m "A: Part A - data audit, cleaning, leakage-free splits, report sections"
git remote add origin https://github.com/<логин>/<репозиторий>.git
git push -u origin main
```
При первом push откроется окно входа в GitHub в браузере (Git Credential Manager). Если просит пароль в консоли: пароль аккаунта не подходит, нужен Personal Access Token (GitHub -> Settings -> Developer settings -> Personal access tokens, право `repo`).

## 3. Остальные участники
```
git clone https://github.com/<логин>/<репозиторий>.git
cd <репозиторий>
git checkout -b part-b          # C: part-c
```
Положить в `data/` свои 8 CSV (они в git не попадут). `artifacts/data_splits.npz` получить от A или пересоздать запуском `02_cleaning_splits.ipynb`.

## 4. Ежедневная работа (у каждого своя ветка)
```
git status
git add 03_baselines.ipynb              # добавлять конкретные файлы, не весь каталог
git commit -m "B: Task 3 - baseline hyperparameter search on validation PR-AUC"
git push -u origin part-b
```
Дальше на GitHub: **Compare & pull request** -> кто-то другой нажимает **Merge**. Потом у всех: `git checkout main` и `git pull`.
- Сообщения коммитов начинаются с буквы части (`A:`, `B:`, `C:`): по ним преподаватель сверит Appendix B.
- Каждый коммитит только свою работу. Один и тот же ноутбук не редактируйте одновременно: конфликты в `.ipynb` решать больно.

## 5. Чего нельзя в репозитории
- Данные CIC-IDS2017 (CSV, zip, PCAP) запрещены заданием.
- Любой файл больше 100 МБ GitHub отклонит. Если коммит уже сделан с большим файлом, просто удалить файл мало: напиши в чат, как переписать историю (`git reset`), пока ничего не отправлено.
- Токены и пароли.

## 6. Перед сдачей
1. Запустить все ноутбуки сверху вниз с видимыми выводами (Kernel -> Restart and run all), сохранить.
2. Выгрузить историю для Appendix B:
   ```
   git log --pretty=format:"%h %an %ad %s" --date=short > docs/git_log.txt
   ```
   Хеши своих коммитов: `git log --author="Фамилия" --oneline`. Вписать в `docs/CONTRIBUTIONS.md`.
3. Заполнить заглушки в `README.md` (название команды, железо, время) и раздел про генеративный ИИ (честно: инструмент, для чего, что проверено вручную; допускается только если преподаватель это объявил).
4. Собрать архив `DLC_A1_semey.zip` без `.git`, без `data/`, без `artifacts/data_splits.npz`; манифест оставить. Ссылку на репозиторий дать в отчёте.

## 7. Частые ошибки
| Ошибка | Что делать |
|---|---|
| `remote: File ... exceeds GitHub's file size limit of 100 MB` | файл нужно убрать из коммита (`git rm --cached <файл>`), добавить в `.gitignore`, сделать коммит заново |
| `rejected ... non-fast-forward` | сначала `git pull`, потом `git push` |
| `fatal: not a git repository` | ты не в папке репозитория: `cd` туда |
| `git status` показывает `data/` | `.gitignore` не подхватился: проверь, что он лежит в корне репозитория |
