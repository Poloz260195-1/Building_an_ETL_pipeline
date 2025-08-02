# Git команды для работы с репозиторием

## 🚀 Первоначальная загрузка проекта в GitHub

### Когда использовать:
- У вас есть готовый проект с файлами
- Вы создали новый пустой репозиторий на GitHub
- Это первый раз загружаете проект

### Последовательность команд:

```bash
# 1. Инициализируем Git репозиторий
git init

# 2. Добавляем все файлы в staging area
git add .

# 3. Создаем первый коммит
git commit -m "Initial commit: описание проекта"

# 4. Добавляем удаленный репозиторий
git remote add origin git@github.com:username/repository-name.git

# 5. Переименовываем ветку в main
git branch -M main

# 6. Отправляем код в GitHub
git push -u origin main
```

### Что делает каждая команда:

| Команда | Что делает |
|---------|------------|
| `git init` | Создает Git репозиторий в текущей папке |
| `git add .` | Добавляет все файлы проекта в staging area |
| `git commit -m "..."` | Создает коммит с описанием изменений |
| `git remote add origin ...` | Связывает локальный репозиторий с GitHub |
| `git branch -M main` | Переименовывает ветку в main (современный стандарт) |
| `git push -u origin main` | Отправляет код в GitHub и устанавливает upstream |

---

## 🔄 Работа с существующим репозиторием

### Когда использовать:
- Репозиторий уже существует на GitHub
- Вы хотите работать с проектом на другом компьютере
- Нужно получить последнюю версию кода

### Получение репозитория:

```bash
# Клонируем репозиторий с GitHub
git clone git@github.com:username/repository-name.git

# Переходим в папку проекта
cd repository-name
```

### Обновление до последней версии:

```bash
# Получаем последние изменения с GitHub
git pull origin main

# Или если вы на другой ветке
git pull origin your-branch-name
```

---

## 👥 Работа в команде (GitHub Flow)

### Правильный подход для командной работы:

```bash
# 1. Обновляемся до последней версии main
git checkout main
git pull origin main

# 2. Создаем новую ветку для своей задачи
git checkout -b feature/new-feature-name

# 3. Работаем в своей ветке
# ... делаем изменения ...

# 4. Добавляем и коммитим изменения
git add .
git commit -m "Add: описание изменений"

# 5. Отправляем свою ветку в GitHub
git push origin feature/new-feature-name

# 6. Создаем Pull Request на GitHub (через веб-интерфейс)
# 7. После одобрения мержим в main
```

### Почему такой подход лучше:

✅ **Безопасность:** Не рискуете сломать main ветку
✅ **Изоляция:** Каждый работает в своей ветке
✅ **Контроль:** Code review через Pull Request
✅ **История:** Четкая история изменений
✅ **Откат:** Легко откатить изменения если что-то пошло не так

---

## 🔄 Процесс Pull Request (GitHub) / Merge Request (GitLab)

### 1. Создание ветки:

```bash
# Переключаемся на main и обновляемся
git checkout main
git pull origin main

# Создаем новую ветку
git checkout -b feature/user-authentication
```

### 2. Работа в ветке:

```bash
# Делаем изменения в файлах
# ...

# Добавляем изменения
git add .

# Коммитим
git commit -m "Add user authentication system"

# Отправляем ветку в репозиторий
git push origin feature/user-authentication
```

### 3. Создание Pull Request:

1. **На GitHub:** Переходите в репозиторий
2. **Нажимаете:** "Compare & pull request"
3. **Заполняете:** Заголовок и описание изменений
4. **Назначаете:** Reviewers (код-ревьюеры)
5. **Создаете:** Pull Request

### 4. Code Review:

- **Reviewers** проверяют код
- **Комментируют** замечания
- **Approve** или **Request changes**

### 5. Merge:

```bash
# После одобрения мержим через GitHub интерфейс
# Или локально:
git checkout main
git pull origin main
git merge feature/user-authentication
git push origin main

# Удаляем ветку после мержа
git branch -d feature/user-authentication
git push origin --delete feature/user-authentication
```

---

## 📝 Внесение изменений в проект

### Стандартный рабочий процесс:

```bash
# 1. Обновляемся до последней версии
git pull origin main

# 2. Добавляем измененные файлы
git add .

# 3. Создаем коммит с описанием изменений
git commit -m "Update: описание изменений"

# 4. Отправляем изменения в GitHub
git push origin main
```

### Альтернативные варианты добавления файлов:

```bash
# Добавить конкретный файл
git add filename.py

# Добавить все файлы определенного типа
git add *.py

# Добавить все файлы в папке
git add folder_name/

# Добавить все измененные файлы
git add -u
```

---

## 🔍 Полезные команды для проверки

### Проверка статуса:

```bash
# Проверяем статус репозитория
git status

# Проверяем подключенные удаленные репозитории
git remote -v

# Проверяем текущую ветку
git branch

# Проверяем историю коммитов
git log --oneline
```

### Просмотр изменений:

```bash
# Показать изменения в файлах
git diff

# Показать изменения в конкретном файле
git diff filename.py

# Показать изменения в staging area
git diff --staged
```

---

## 🛠 Работа с ветками

### Создание новой ветки:

```bash
# Создать и переключиться на новую ветку
git checkout -b new-feature

# Или современный способ
git switch -c new-feature
```

### Переключение между ветками:

```bash
# Переключиться на ветку
git checkout branch-name

# Или современный способ
git switch branch-name
```

### Слияние веток:

```bash
# Переключиться на основную ветку
git checkout main

# Слить изменения из другой ветки
git merge branch-name

# Отправить изменения
git push origin main
```

---

## 🚨 Решение проблем

### Если репозиторий уже существует:

```bash
# Удалить существующий remote
git remote remove origin

# Добавить правильный remote
git remote add origin git@github.com:username/repository-name.git
```

### Если есть конфликты при pull:

```bash
# Отменить текущие изменения
git reset --hard HEAD

# Или разрешить конфликты вручную, затем:
git add .
git commit -m "Resolve conflicts"
```

### Если нужно отменить последний коммит:

```bash
# Отменить последний коммит, но сохранить изменения
git reset --soft HEAD~1

# Полностью отменить последний коммит
git reset --hard HEAD~1
```

### Если нужно отменить мерж:

```bash
# Отменить последний мерж
git reset --hard HEAD~1

# Или создать revert коммит
git revert HEAD
```

---

## 📋 Чек-лист перед загрузкой

- [ ] Все файлы проекта готовы
- [ ] Создан репозиторий на GitHub
- [ ] Настроен SSH ключ или есть логин/пароль
- [ ] Вы находитесь в правильной папке проекта
- [ ] Нет конфликтующих файлов
- [ ] `.gitignore` настроен правильно
- [ ] README.md содержит описание проекта

---

## 🎯 Быстрые команды

### Для ежедневной работы:

```bash
# Получить обновления
git pull origin main

# Добавить изменения
git add .

# Создать коммит
git commit -m "Update: краткое описание"

# Отправить изменения
git push origin main
```

### Для проверки статуса:

```bash
# Быстрая проверка
git status

# Посмотреть последние коммиты
git log --oneline -5
```

### Для работы с ветками:

```bash
# Создать и переключиться на ветку
git checkout -b feature-name

# Переключиться на main
git checkout main

# Удалить ветку
git branch -d feature-name
```

---

## 📝 Полезные советы

1. **Пишите понятные сообщения коммитов:**
   - `git commit -m "Add user authentication"`
   - `git commit -m "Fix bug in data processing"`
   - `git commit -m "Update documentation"`

2. **Регулярно делайте pull перед push:**
   - Всегда обновляйтесь перед внесением изменений

3. **Используйте ветки для новых функций:**
   - Создавайте отдельные ветки для больших изменений

4. **Проверяйте статус перед коммитом:**
   - `git status` покажет, какие файлы изменены

5. **Используйте .gitignore:**
   - Добавляйте файлы, которые не должны попадать в репозиторий

6. **Для командной работы:**
   - Всегда работайте в отдельных ветках
   - Используйте Pull Request для мержа
   - Делайте code review перед мержем
   - Обновляйте main перед созданием новой ветки 