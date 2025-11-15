# Планер Путешествий


## 1. Требования

- Функциональные требования
    - Какой-то user case 
    - ...
    - *Что то, что сделаем потом*
- Нефункциональные требования
	- MVP
		- DAU: 300 пользователей
		- RPS
			- Write: 1/10 всех пользователей создают поездки в случайное время 
				- **<1 RPS**
			- Read: Каждый пользователь 10 раз в день смотрит свои поездки в случайное время
                - **<1 RPS**
		- SLA: 90% (Возможный downtime 36 дней в год)
	- Целевой продукт
		- DAU: 20.000 пользователей 
		- RPS
			- Write: 1/10 пользователей на протяжении всего дня создаёт поездки в случайное время 
				- 20000 / 10 / 24 / 60 / 60
				- **<1 RFS**
			- Read: Каждый юзер 10 раз в день смотрит свои поездки в случайное время 
				- 20000 * 10 / 24 / 60 / 60
				- **≈2 RPS**
		- SLA: 99,99% (Возможный downtime 52 минуты в год)

## 2. Границы системы
- **Внешние сервисы**
    - Сервис для получения средней погоды климата в определённом месте в определённое время
    - Сервис для получения географических координат по городу/старне

## 3. Компоненты системы и потоки данных

![context](/docs/images%20/architecture-example.png)

### Масштабирование

- Для реализации требований целевого проекта необходимо
	- тут пока тоже пусто 

### Схемы бизнес-процессов

#### Учитель задает ДЗ

- Для уменьшения количества перезаписывания файлов с картинками Frontend загружает картинки напрямую в S3
- Необходимо реализовать SSE или WS для уведомления пользователя об окончании загрузки ДЗ

```mermaid
sequenceDiagram
  actor Teacher
  participant Frontend
  participant Backend
  participant Database@{ "type" : "database" }
  participant S3@{ "type" : "database" }

  Teacher ->> Frontend: Add Homework<br>Student, Text, Images
  Frontend -->> Teacher: In Progress...
  Frontend ->> Backend: Get presigned url
  Backend ->> S3: generate_presigned_url
  S3 -->> Backend: presigned_url
  Backend -->> Frontend: presigned_url
  Frontend ->> S3: Upload image
  S3 -->> Frontend: Ok
  Frontend ->> Backend: Send Homework<br>StudentId, Text, ImageUrls
  Backend ->> Database: Save Homework
  Backend -->> Frontend: Ok
  Frontend -->> Teacher: Ok
```

## 4. API, модель данных

### API
```
GET: /api/presigned-url
```
```
POST: /api/homework
{
	StudentId
	Text
	ImageUrl[]
}
```

### Database

```mermaid
erDiagram
  Homework {
    uint Id
    uint StudentId
    string Text
  }

  HomeworkImages {
    uint Id
    uint HomeworkId
    string ImageUrl
  }

  Homework ||--|| HomeworkImages : link
```

## 5. Выбор конкретных технологий

- Языки и стеки для Frontend
- Языки и стеки для Backend
- Реализации БД

## 6. Компоненты

### Backend

![containers](images/components.png)