# День 2 · Как проверить реестр заявок · Пара 2 · 3 курс РПО

## Какие действия вы выполнили и на каких данных?

Я создала форму на сайте, подключила её к Google Таблицам и GA4. Отправила две тестовые заявки: одну с источником direct, вторую из telegram с кампанией winter_post. Также импортировала CSV-файл и очистила данные с помощью формул.

## Как сработали проверки пустой формы и дубля? Какие записи появились и где ошибочные даты?

Пустая форма не отправляется, браузер просит заполнить поля. При повторной отправке одинаковой заявки система находит дубликат и блокирует его.
После импорта появилось 8 записей: от REQ-001 до REQ-008. Ошибочные даты обнаружились в REQ-003 и REQ-008, вместо них отображается #VALUE!.

## Скрины
![1 screen](screens/screen_01.png)

![2 screen](screens/screen_02.png)

![3 screen](screens/screen_03.png)

![4 screen](screens/screen_04.png)

![5 screen](screens/screen_05.png)

![6 screen](screens/screen_06.png)

![7 screen](screens/screen_07.png)

![8 screen](screens/screen_08.png)

![9 screen](screens/screen_09.png)

![10 screen](screens/screen_10.png)

![11 screen](screens/screen_11.png)

![12 screen](screens/screen_12.png)

![13 screen](screens/screen_13.png)

![14 screen](screens/screen_14.png)

![15 screen](screens/screen_15.png)
