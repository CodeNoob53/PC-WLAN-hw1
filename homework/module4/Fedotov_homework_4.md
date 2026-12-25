# Домашнє завдання до модуля 4: Інфраструктура та мережі в DevOps

Середовище: віртуальна машина Ubuntu 22.04 LTS у Hyper-V, Docker.

---

## Завдання 1. Таблиця маршрутизації

Команда:

```bash
ip route
```

Результат:

```text
default via 172.17.16.1 dev eth0 proto dhcp metric 100
169.254.0.0/16 dev eth0 scope link metric 1000
172.17.16.0/20 dev eth0 proto kernel scope link src 172.17.31.158 metric 100
172.18.0.0/16 dev docker0 proto kernel scope link src 172.18.0.1 linkdown
```

### Аналіз

| Параметр | Значення |
|---|---|
| Default Gateway | `172.17.16.1` (отриманий по DHCP, віртуальна мережа Hyper-V) |
| Мережевий інтерфейс | `eth0` |

Запис `default via <адреса>` - це маршрут за замовчуванням: пакет, для якого немає точнішого маршруту, відправляється на вказаний шлюз. Система обирає маршрут за правилом найдовшого збігу префікса (longest prefix match): спочатку перевіряються конкретніші мережі, а `default` (`0.0.0.0/0`) спрацьовує останнім.

Інші маршрути: `172.17.16.0/20` - локальна мережа VM (адреса `172.17.31.158`), `169.254.0.0/16` - link-local, `172.18.0.0/16` - внутрішня мережа Docker на мості `docker0`. Позначка `linkdown` означає, що на момент перевірки жоден контейнер не був запущений.

---

## Завдання 2. Ланцюги Firewall

Команда:

```bash
sudo iptables -L -n
```

`-L` показує правила, `-n` - адреси й порти числами. Без `-t` виводиться таблиця `filter`.

Результат:

```text
Chain INPUT (policy ACCEPT)
target     prot opt source               destination

Chain FORWARD (policy DROP)
target     prot opt source               destination
DOCKER-USER  all  --  0.0.0.0/0            0.0.0.0/0
DOCKER-FORWARD  all  --  0.0.0.0/0            0.0.0.0/0

Chain OUTPUT (policy ACCEPT)
target     prot opt source               destination

Chain DOCKER (1 references)
target     prot opt source               destination
DROP       all  --  0.0.0.0/0            0.0.0.0/0

Chain DOCKER-BRIDGE (1 references)
target     prot opt source               destination
DOCKER     all  --  0.0.0.0/0            0.0.0.0/0

Chain DOCKER-CT (1 references)
target     prot opt source               destination
ACCEPT     all  --  0.0.0.0/0            0.0.0.0/0            ctstate RELATED,ESTABLISHED

Chain DOCKER-FORWARD (1 references)
target     prot opt source               destination
DOCKER-CT  all  --  0.0.0.0/0            0.0.0.0/0
DOCKER-INTERNAL  all  --  0.0.0.0/0            0.0.0.0/0
DOCKER-BRIDGE  all  --  0.0.0.0/0            0.0.0.0/0
ACCEPT     all  --  0.0.0.0/0            0.0.0.0/0

Chain DOCKER-INTERNAL (1 references)
target     prot opt source               destination

Chain DOCKER-USER (1 references)
target     prot opt source               destination
```

### Аналіз

| Ланцюг | Які пакети обробляє | Default Policy |
|---|---|---|
| `INPUT` | Адресовані самому хосту | `ACCEPT` |
| `FORWARD` | Транзитні: проходять через хост далі | `DROP` |
| `OUTPUT` | Створені самим хостом | `ACCEPT` |

Ланцюги з префіксом `DOCKER` створив Docker. Політика `DROP` у `FORWARD` означає, що транзитний пакет відкидається, якщо його не дозволило жодне правило. Вивід отримано до запуску контейнерів.

**Різниця між `INPUT` і `FORWARD`:** після рішення про маршрутизацію пакет, призначений самому хосту (наприклад, SSH-підключення до нього), потрапляє в `INPUT`. Пакет з чужою адресою призначення, який хост пересилає як маршрутизатор (зокрема трафік до контейнерів і від них), проходить через `FORWARD`. Тому правило в `INPUT` не обмежує трафік до контейнера.

---

## Завдання 3. Мережева ізоляція в Docker

Команди:

```bash
sudo docker run -d --name test-net nginx
sudo docker inspect test-net
```

Результат (секція `NetworkSettings`, скорочено до потрібних полів):

```text
"NetworkSettings": {
    "Ports": {
        "80/tcp": null
    },
    "Networks": {
        "bridge": {
            "Gateway": "172.18.0.1",
            "IPAddress": "172.18.0.2",
            "MacAddress": "5e:68:a6:30:46:e4",
            "IPPrefixLen": 16
        }
    }
}
```

### Аналіз

| Параметр | Значення |
|---|---|
| IP-адреса контейнера | `172.18.0.2` |
| Docker-мережа | `bridge` |
| Gateway | `172.18.0.1` (адреса моста `docker0`) |

Контейнер має власний network namespace: свої інтерфейси, таблицю маршрутів і порти. Пара віртуальних інтерфейсів (`veth`) з'єднує його з віртуальним мостом `docker0` на хості. `"80/tcp": null` означає, що порт контейнера не опублікований на хості.

**Чому IP недоступний з інтернету:** це приватна адреса (RFC 1918) внутрішньої мережі, яка існує лише на цьому хості. Інтернет-маршрутизатори не мають до неї маршруту. Вихід контейнера назовні працює через NAT (masquerade), а вхідні з'єднання потрібно явно прокинути (port mapping).

---

## Завдання 4. Port Mapping та NAT

Команди:

```bash
sudo docker run -d -p 8080:80 --name web-server nginx
curl -I http://localhost:8080
sudo iptables -t nat -L -n
```

Результат `curl`:

```text
HTTP/1.1 200 OK
Server: nginx/1.31.11
Date: Fri, 25 Dec 2026 10:47:48 GMT
Content-Type: text/html
Content-Length: 896
Last-Modified: Wed, 02 Dec 2026 17:52:24 GMT
Connection: keep-alive
ETag: "6b105ad8-380"
Accept-Ranges: bytes
```

Результат `iptables`:

```text
Chain PREROUTING (policy ACCEPT)
target     prot opt source               destination
DOCKER     all  --  0.0.0.0/0            0.0.0.0/0            ADDRTYPE match dst-type LOCAL

Chain INPUT (policy ACCEPT)
target     prot opt source               destination

Chain OUTPUT (policy ACCEPT)
target     prot opt source               destination
DOCKER     all  --  0.0.0.0/0           !127.0.0.0/8          ADDRTYPE match dst-type LOCAL

Chain POSTROUTING (policy ACCEPT)
target     prot opt source               destination
MASQUERADE  all  --  172.18.0.0/16        0.0.0.0/0

Chain DOCKER (2 references)
target     prot opt source               destination
DNAT       tcp  --  0.0.0.0/0            0.0.0.0/0            tcp dpt:8080 to:172.18.0.3:80
```

### NAT-правило для порту 8080

Контейнер `web-server` отримав адресу `172.18.0.3`:

```text
DNAT       tcp  --  0.0.0.0/0            0.0.0.0/0            tcp dpt:8080 to:172.18.0.3:80
```

### Як це працює

1. Зовнішній клієнт звертається на IP-адресу хоста, порт 8080. Адреса контейнера йому невідома.
2. У таблиці `nat` пакет із ланцюга `PREROUTING` переходить у ланцюг `DOCKER`.
3. Правило `DNAT` замінює адресу та порт призначення на адресу контейнера і порт 80.
4. Пакет маршрутизується на міст `docker0`, проходить `FORWARD` і потрапляє в контейнер.
5. У відповіді відстеження з'єднань (conntrack) виконує зворотну заміну, тому клієнт бачить відповідь від хоста.

Запит `curl localhost:8080` з самого хоста проходить інакше: правило в ланцюгу `OUTPUT` не стосується адрес `127.0.0.0/8`, тому такий запит приймає процес `docker-proxy` і передає в контейнер.

`-p 8080:80` відкриває порт на всіх інтерфейсах хоста. Якщо сервіс потрібен лише локально, варто писати `-p 127.0.0.1:8080:80`.

---

## Завдання 5. Kubernetes: Pod і Service

### Чому контейнери в одному Pod спілкуються через localhost

Усі контейнери Pod мають спільний network namespace: одну IP-адресу, спільний loopback і спільний простір портів. Тому один контейнер звертається до іншого як `localhost:<порт>` без мережевої маршрутизації. З цієї ж причини два контейнери одного Pod не можуть слухати той самий порт.

### Навіщо Service (ClusterIP), якщо в Pod є власна IP

Pod'и тимчасові: після перезапуску, оновлення чи масштабування з'являються нові Pod'и з іншими адресами. Service дає сталу віртуальну IP-адресу та DNS-ім'я, знаходить потрібні Pod'и за мітками (labels) і розподіляє між ними трафік. Клієнту не треба знати, скільки Pod'ів зараз працює і де вони.

### Роль kube-proxy

`kube-proxy` працює на кожному вузлі, стежить через API Kubernetes за змінами Service та списку готових Pod'ів і оновлює правила `iptables` або `IPVS`. Ці правила перенаправляють трафік із ClusterIP на IP-адресу одного з Pod'ів (той самий принцип DNAT, що й у завданні 4). У таких режимах трафік іде через правила ядра, а не через сам процес `kube-proxy`.
