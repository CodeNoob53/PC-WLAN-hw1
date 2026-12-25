<div align="center">

# Комп'ютерні мережі та WLAN

![Ubuntu](https://img.shields.io/badge/Ubuntu-E95420?style=for-the-badge&logo=ubuntu&logoColor=white)
![Hyper-V](https://img.shields.io/badge/Hyper--V-0078D4?style=for-the-badge&logo=windows11&logoColor=white)
![Linux](https://img.shields.io/badge/Linux-FCC624?style=for-the-badge&logo=linux&logoColor=black)
![Markdown](https://img.shields.io/badge/Markdown-000000?style=for-the-badge&logo=markdown&logoColor=white)

**Практичні домашні завдання з курсу «Комп'ютерні мережі»**

</div>

---

## Про репозиторій

Цей репозиторій містить виконані домашні завдання з курсу **основ комп'ютерних мереж**. Кожен модуль охоплює окрему тему: від базових мережевих понять і моделей OSI та TCP/IP до практичної діагностики.

Усі завдання виконані в середовищі **Ubuntu 22.04 LTS** на віртуальній машині **Hyper-V** (мережа Default Switch). Публічні IP-адреси в звітах замасковано.

---

## Структура репозиторію

```
hw1/
├── homework/
│   ├── module1/
│   │   └── Fedotov_homework_1.md
│   ├── module2/
│   │   ├── images/
│   │   │   └── terminal.png
│   │   └── Fedotov_homework_2.md
│   ├── module3/
│   │   ├── api.py
│   │   └── Fedotov_homework_3.md
│   ├── module4/
│   │   └── Fedotov_homework_4.md
│   └── module5/
│       ├── images/
│       │   └── tcpdump.png
│       └── Fedotov_homework_5.md
└── README.md
```

---

## Домашні завдання

| # | Модуль | Теми | Посилання |
|---|--------|------|-----------|
| 1 | Module 1 | Основи комп'ютерних мереж: `ip a` (інтерфейс, MAC, IP, маска, gateway, broadcast, hosts), `ip r` (маршрути, DHCP), публічна IP-адреса (`curl ifconfig.io`), NAT, рівні моделі OSI | [Переглянути](homework/module1/Fedotov_homework_1.md) |
| 2 | Module 2 | Транспортний рівень та служби мережі: відкриті порти та процеси (`ss`), перевірка з'єднань і порівняння TCP та UDP (`nc`), DNS-резолвінг (`dig`, `resolvectl`) | [Переглянути](homework/module2/Fedotov_homework_2.md) |
| 3 | Module 3 | Веб-протоколи та прикладний рівень: HTTP-статуси й методи (`curl`), TLS-сертифікат (`openssl`), безпека cookies, вибір WebSocket та gRPC | [Переглянути](homework/module3/Fedotov_homework_3.md) |
| 4 | Module 4 | Інфраструктура та мережі в DevOps: маршрутизація (`ip route`), firewall (`iptables`), мережі Docker, port mapping і DNAT, Pod та Service у Kubernetes | [Переглянути](homework/module4/Fedotov_homework_4.md) |
| 5 | Module 5 | Діагностика та безпека мереж: TCP handshake (`tcpdump`), reverse proxy Nginx, алгоритми балансування, NetworkPolicy, IDS/IPS та Defense in Depth | [Переглянути](homework/module5/Fedotov_homework_5.md) |

---
