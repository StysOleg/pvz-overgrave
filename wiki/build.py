#!/usr/bin/env python3
"""Builds the wiki into docs/. Levels, prices and the unlock order come straight from code/build_overgrave.py."""
import sys,os,re,types
H=os.path.dirname(os.path.abspath(__file__)); D=H+'/../docs'
sys.modules.setdefault('keystone',types.SimpleNamespace(Ks=lambda *a:None,KS_ARCH_X86=0,KS_MODE_32=0))
sys.path.insert(0,H+'/../code'); import build_overgrave as B
VER=re.search(r'Version\s*= "([\d.]+)"',open(H+'/../installer/core.go').read()).group(1)
SITE='https://stysoleg.github.io/pvz-overgrave/'; GOOGLE='lCqEZauy6gie0pHtYcuV-elVWmTLmSf5RrY3rcBJBec'
REPO='https://github.com/StysOleg/pvz-overgrave'; EXE=REPO+'/raw/main/Overgrave-Setup.exe'

# id: (name, price in the original, recharge in the original in 1/100 s)
P={0:('Горохострел',100,750),1:('Подсолнух',50,750),2:('Вишня',150,5000),3:('Орех',50,3000),4:('Картофельная мина',25,3000),5:('Снежный горох',175,750),6:('Зубастик',150,750),7:('Повторитель',200,750),8:('Гриб-пыхтелка',0,750),9:('Солнцегриб',25,750),10:('Дымогриб',75,750),11:('Могильный гриб',75,750),12:('Гипногриб',75,3000),13:('Трусогриб',25,750),14:('Ледяной гриб',75,5000),15:('Гриб судного дня',125,5000),16:('Кувшинка',25,750),17:('Кабачок',50,3000),18:('Тройной горохострел',325,750),19:('Водоросль',25,3000),20:('Халапеньо',125,5000),21:('Колючка',100,750),22:('Факел',175,750),23:('Шип-орех',125,3000),24:('Морской гриб',0,3000),25:('Фонарь',25,3000),26:('Кактус',125,750),27:('Вертушка',100,750),28:('Перегретый горохострел',125,750),29:('Звездоплод',125,750),30:('Солнечная тыква',125,3000),31:('Магнитогриб',100,750),32:('Капустомёт',100,750),33:('Горшок',25,750),34:('Кукурузомёт',100,750),35:('Кофейное зерно',75,750),36:('Орех-должник',50,750),37:('Зонтик',100,750),38:('Кровавый подсолнух',50,3000),39:('Дынемёт',300,750),
 40:('Пулемётный горохострел',250,5000),41:('Двойной подсолнух',150,5000),42:('Мрачный гриб',150,5000),43:('Рогоз',225,5000),44:('Ледяная дыня',200,5000),47:('Кукурузная пушка',500,5000)}
COST=lambda i:B.COST.get(i,P[i][1]); REF=lambda i:B.REFRESH.get(i,P[i][2])
lvl=lambda L:f'{(L-1)//10+1}-{(L-1)%10+1}'
sec=lambda r:f'{r/100:g}'.replace('.',',')+' с'
AFTER={}; n=0
for L in range(1,51):
    if L%5==4: continue
    n+=1
    if n<40: AFTER[B.ORDER[n]]=L
UNLOCK=lambda i:'есть сразу' if i==0 else f'после {lvl(AFTER[i])}'
# what else changed: id -> note
NOTE={1:'Здоровье 200 вместо 300',4:'Взводится за 10 секунд вместо 15',5:'Замедляет на 7 секунд вместо 10',9:'Вырастает за 80 секунд вместо 120',14:'Замедляет после заморозки на 26 секунд вместо 20',15:'Воронка держится 4 минуты вместо 3',26:'Урон 30 вместо 20',29:'Стреляет на четверть чаще',31:'Отдыхает 11 секунд вместо 15',32:'Урон 50 вместо 40',34:'Масло в среднем раз в 6 бросков, а не в 4',39:'Бросает чуть реже',42:'Здоровье 200 вместо 300',43:'Урон 30 вместо 20',44:'Бросает чуть реже'}
# new plants: id, slug, replaces, what it does, good for, beware
NEW=[(38,'blood','Ромашка','Каждый раз даёт два солнца вместо одного, но тратит на это четверть здоровья. После четвёртого урожая вянет.','Быстро разогнать экономику в начале уровня.','Нужно постоянно подсаживать новые. Раненый завянет ещё раньше.'),
 (36,'debtnut','Чеснок','Бесплатная стена с запасом здоровья 2500. Если зомби её доедят, с твоего счёта спишется 100 солнца.','Выиграть время, когда солнца нет совсем.','Если стена почти съедена, выкопай её сам: за это не списывают.'),
 (28,'hotpea','Двусторонний горохострел','Чем дольше стреляет вперёд, тем чаще: пауза между выстрелами падает с 1,5 до 0,5 секунды. Потом перегревается и 10 секунд вперёд не стреляет.','Разбирать толстых одиночек.','Ставь рядом второго стрелка, чтобы прикрыть остывание.'),
 (23,'thornnut','Высокий орех','Ранит того, кто его грызёт, и броня от этого не спасает. Держится долго: 8000 здоровья.','Против ведра и футболиста: шипы бьют мимо шлема.','Добить зомби не может, нужен стрелок сзади.'),
 (30,'pumpkin','Тыква','Закрывает растение и платит, пока её едят: примерно 310 солнца за всю тыкву.','Ставить на самой опасной линии.','Если её не грызут, она не приносит ничего.')]
# zombies: slug, type id, name, tag, group, what, how to beat
Z=[('editor',5,'Редактор','Зомби с газетой','new','Пока читает, спокоен. Газета держит 300 урона, вдвое больше обычного. Порвёшь её, и у него сразу 900 здоровья, укусы в пять раз сильнее, а холод на него больше не действует.','Раздави кабачком или взорви, пока газета цела.'),
 ('sapper',15,'Сапёр','Зомби с табакеркой','new','Потеряв две трети здоровья, поджигает заряд и через секунду взрывается, забирая растения рядом. Остановить его уже нельзя.','Убивай издалека. Вишня и халапеньо сжигают его сразу.'),
 ('mirror',6,'Зеркальщик','Зомби с дверью','new','Дверь отражает обычный и снежный горох обратно в твои растения. Сама дверь при этом тоже портится.','Огненный горох дверь не отражает. Ещё помогают дымогриб и кабачок.'),
 ('thief',17,'Вор','Зомби-шахтёр','new','Приходит под землёй с тыла и крадёт солнце, пока ест: до 100 с одного растения.','Магнитогриб отбирает кирку. Держи защиту на задней линии.'),
 ('flag',1,'Командир','Зомби с флагом','new','Пока он жив, все зомби на его линии идут на 30% быстрее.','Убирай первым: вишня, халапеньо, кабачок.'),
 ('',26,'Садовник','Зомби-горохострел','new','Съеденное растение встаёт как зомби. Из ореха выходит зомби-орех, из кабачка зомби-кабачок.','Не корми его орехами, нужен быстрый урон.'),
 ('catapult',22,'Гробовщик','Зомби на катапульте','new','Кидает черепа в самое дорогое растение на линии, а не в заднее.','Прикрой дорогое зонтиком.'),
 ('bungee',20,'Грабитель могил','Тарзанщик','new','Уносит растение и прихватывает 50 солнца.','Зонтик не даёт ему ничего украсть.'),
 ('hearse',12,'Ледовый катафалк','Ледовый комбайн','new','Если разбить его выстрелами, наружу вылезает зомби с конусом.','Проколи колючкой или сожги: тогда пассажир не выйдет.'),
 ('zombie',0,'Обычный зомби','','old','Когда здоровья остаётся меньше двух третей, идёт на 40% быстрее.','Добивай сразу, не распыляй огонь.'),
 ('cone',2,'С конусом','','old','Без конуса бежит на 80% быстрее.','Держи орех: до него он добежит уже слабым.'),
 ('bucket',4,'С ведром','','old','Ведро держит 1500 урона вместо 1100, зато идёт он на 20% медленнее.','Шип-орех ранит мимо ведра.'),
 ('pole',3,'Прыгун с шестом','','old','После прыжка бежит в полтора раза быстрее.','Поставь дешёвую приманку впереди.'),
 ('football',7,'Футболист','','old','Кусает втрое сильнее.','Кабачок или Шип-орех.'),
 ('dancer',8,'Танцор','','old','Лечит всех зомби на своей линии, примерно на 12 здоровья в секунду.','Убивай его раньше остальных.'),
 ('snorkel',11,'Ныряльщик','','old','Кусает вдвое сильнее.','Водоросль утащит его под воду.'),
 ('dolphin',14,'Наездник на дельфине','','old','Кусает вдвое сильнее.','Водоросль или высокая стена на воде.'),
 ('balloon',16,'На воздушном шаре','','old','Летают парами. Без шара бежит на 60% быстрее.','Вертушка сдувает обоих, кактус сбивает по одному.'),
 ('pogo',18,'На пого-стике','','old','Без палки бежит на 60% быстрее.','Шип-орех останавливает прыжки.'),
 ('imp',24,'Бес','','old','Кусает втрое сильнее.','Держи защиту в задних рядах.'),
 ('gargantuar',23,'Гаргантюа','','old','Бросает беса, потеряв четверть здоровья, а не половину.','Готовь защиту сзади ещё до первого выстрела.'),
 ('bobsled',13,'Бобслеисты','','look','',''),('ladder',21,'Могильщик','Зомби с лестницей','old','Ставит костяную лестницу вдвое быстрее.','Магнитогриб отбирает лестницу.'),('yeti',19,'Йети','','look','','')]
BY={z[1]:z for z in Z}; BACKUP={9,24}
SPECIAL={5:'мини-игра с орехами',10:'карточки едут по ленте',15:'мини-игра с молотком',20:'карточки едут по ленте',25:'мини-игра',30:'карточки едут по ленте',35:'мини-игра с вазами',40:'карточки едут по ленте',45:'мини-игра',50:'<a href="zombies.html#boss">битва с Зомбоссом</a>'}
ZONES=[('Двор днём','Газонокосилки есть только здесь.'),('Двор ночью','Солнце с неба не падает.'),('Бассейн','Две линии по воде.'),('Туман','Правую часть поля не видно.'),('Крыша','Сажать можно только в горшки.')]

NAV=[('index.html','Газон'),('plants.html','Растения'),('zombies.html','Зомби'),('levels.html','Уровни'),('install.html','Установка')]
def page(f,title,desc,body,js=''):
    nav=''.join(f'<a href="{u}"{" aria-current=page" if u==f else ""}>{t}</a>' for u,t in NAV)
    t='PvZ: Overgrave — мод на Plants vs. Zombies, вики' if f=='index.html' else title+' | PvZ: Overgrave, мод на Plants vs. Zombies'
    open(f'{D}/{f}','w',encoding='utf-8').write(f'''<!doctype html>
<html lang="ru"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{t}</title><meta name="description" content="{desc}"><link rel="canonical" href="{SITE}{"" if f=="index.html" else f}"><meta name="google-site-verification" content="{GOOGLE}" /><meta name="theme-color" content="#2b2040"><link rel="icon" href="icon.svg" type="image/svg+xml">
<meta property="og:type" content="website"><meta property="og:url" content="{SITE}{"" if f=="index.html" else f}"><meta property="og:title" content="{t}"><meta property="og:description" content="{desc}"><link rel="stylesheet" href="style.css"></head>
<body><a class="skip" href="#main">К содержанию</a>
<header class="top"><div class="wrap"><a class="logo" href="index.html" lang="en">PvZ: Overgrave</a><nav aria-label="Разделы">{nav}</nav></div></header>
<main id="main">{body}</main>
<footer class="foot"><div class="wrap"><p>Версия мода {VER}. Команда <span lang="en">Sunless Team</span>. <a href="{REPO}">Исходники на GitHub</a></p>
<p>Любительский бесплатный мод. Plants vs. Zombies, её персонажи и графика принадлежат PopCap Games и Electronic Arts, к моду они отношения не имеют.</p></div></footer>{f"<script>{js}</script>" if js else ""}</body></html>''')
img=lambda s,alt='',c='':f'<img src="img/{s}.png" alt="{alt}" loading="lazy"{f" class={c}" if c else ""}>'

# ---- index: the lawn is the index
L=[(1,1,'blood'),(2,2,'hotpea'),(1,3,'pumpkin'),(3,4,'thornnut'),(2,5,'debtnut'),(6,1,'mirror'),(8,1,'balloon'),(5,2,'editor'),(7,2,'football'),(9,2,'flag'),(6,3,'sapper'),(8,3,'gargantuar'),(5,4,'thief'),(7,4,'dancer'),(9,4,'bungee'),(6,5,'cone'),(8,5,'catapult')]
NM={p[1]:(P[p[0]][0],'plants.html') for p in NEW}|{z[0]:(z[2],'zombies.html') for z in Z if z[0]}
lawn=''.join(f'<a class="u {"pl" if NM[s][1][0]=="p" else "zo"} {"big" if s in("gargantuar","catapult") else ""}" style="--c:{c};--r:{r}" href="{NM[s][1]}#{s}"><img src="img/{s}.png" alt=""><span>{NM[s][0]}</span></a>' for c,r,s in sorted(L,key=lambda x:(x[1],x[0])))
page('index.html','',"Хардкорный мод на Plants vs. Zombies (ПвЗ): новые растения и зомби, 50 переделанных уровней. Вики и бесплатная установка.",f'''
<section class="hero"><div class="wrap"><h1>Газон зарос. Мёртвые тоже.</h1><p>Overgrave, хардкорный мод для первой Plants vs. Zombies: пять новых растений, девять новых зомби и 50 переделанных уровней. Нажми на любого на газоне, чтобы узнать, что он умеет.</p></div>
<div class="lawnbox"><div class="lawn" role="group" aria-label="Растения и зомби мода">{lawn}</div></div></section>
<section class="wrap split"><div><h2>Что поменялось</h2><ul class="plain"><li>На старте 75 солнца, с неба оно падает реже. Собирается само.</li><li>Газонокосилки есть только в первой зоне.</li><li>Паузы между волнами короче примерно на четверть, волны сильнее.</li><li>Растения открываются <a href="plants.html#order">в другом порядке</a>, у многих другая цена.</li><li>У старых зомби тоже появились <a href="zombies.html#old">свои привычки</a>.</li></ul></div>
<div class="slab"><h2>Поставить мод</h2><p>Нужна своя Plants vs. Zombies, английская версия 1.0.0.1051. Оригинал игры мод не трогает.</p><p><a class="btn" href="{EXE}">Скачать установщик {VER}</a></p><p><a href="install.html">Как установить и обновить</a></p></div></section>''')

# ---- plants
def delta(a,b,f=str): return f'<td class="n">{f(b)}</td>' if a==b else f'<td class="n {"up" if b>a else "down"}"><s>{f(a)}</s> <b>{f(b)}</b></td>'
ent=''.join(f'''<article class="entry" id="{s}"><div class="pic lawnpic">{img(s,P[i][0])}</div><div><h3>{P[i][0]}</h3><p class="was">Раньше: {was.lower()}</p>
<dl class="facts"><div><dt>Цена</dt><dd>{COST(i)}</dd></div><div><dt>Перезарядка</dt><dd>{sec(REF(i))}</dd></div><div><dt>Открывается</dt><dd>{UNLOCK(i)}</dd></div></dl>
<p>{what}</p><p><b>Когда брать.</b> {good}</p><p><b>Осторожно.</b> {bad}</p></div></article>''' for i,s,was,what,good,bad in NEW)
newid={p[0]:p[1] for p in NEW}
row=lambda i,w:f'<tr><th scope="row">{f"<a href=#{newid[i]}>{P[i][0]}</a>" if i in newid else P[i][0]}</th><td>{w}</td>{delta(P[i][1],COST(i))}{delta(P[i][2],REF(i),sec)}<td>{NOTE.get(i,"")}</td></tr>'
page('plants.html','Растения','Новые растения мода Overgrave для Plants vs. Zombies: что делают, сколько стоят и когда открываются. Цены всех растений.',f'''
<div class="wrap"><h1>Растения</h1><p class="lead">Пять растений получили новую роль. Остальные открываются в другом порядке, у многих другая цена, а у некоторых и сила.</p></div>
<div class="wrap entries">{ent}</div>
<div class="wrap"><h2 id="order">Порядок открытия и цены</h2><p>Если цена или перезарядка изменились, зачёркнуто старое значение. Красное стало хуже для игрока, зелёное лучше.</p>
<div class="scroll"><table><thead><tr><th>Растение</th><th>Открывается</th><th class="n">Цена</th><th class="n">Перезарядка</th><th>Что ещё</th></tr></thead><tbody>{''.join(row(i,UNLOCK(i)) for i in B.ORDER)}</tbody></table></div>
<h2>Улучшения из магазина</h2><div class="scroll"><table><thead><tr><th>Растение</th><th>Где взять</th><th class="n">Цена</th><th class="n">Перезарядка</th><th>Что ещё</th></tr></thead><tbody>{''.join(row(i,'магазин Дейва') for i in P if i>39)}</tbody></table></div></div>''')

# ---- zombies
LV={t:[l for l,z in B.LEVELS.items() if t in z] for t in range(33)}
def where(t):
    if t==0: return 'на всех уровнях'
    if t==24: return 'вместе с Гаргантюа'
    if t==19: return 'случайная встреча, как в оригинале'
    return 'уровни '+', '.join(map(lvl,LV[t])) if LV[t] else ''
def ze(z):
    s,t,nm,was,g,what,how=z
    pic=f'<div class="pic nightpic">{img(s,nm)}{img("editor_mad","Редактор без газеты") if s=="editor" else ""}</div>' if s else ''
    return f'''<article class="entry{" nopic" if not s else ""}" id="{s or "gardener"}">{pic}<div><h3>{nm}</h3>{f'<p class="was">Раньше: {was[0].lower()+was[1:]}</p>' if was else ''}<p>{what}</p><p><b>Как победить.</b> {how}</p><p class="where">Где: <a href="levels.html{f'?z={t}' if LV[t] else ''}">{where(t)}</a></p></div></article>'''
look=''.join(f'<figure id="{z[0]}">{img(z[0],z[2])}<figcaption>{z[2]}</figcaption></figure>' for z in Z if z[4]=='look')
page('zombies.html','Зомби','Все новые и изменённые зомби мода Overgrave для Plants vs. Zombies: что умеют и как их победить.',f'''
<div class="wrap"><h1>Зомби</h1><p class="lead">Девять стали совсем другими, у тринадцати старых новые привычки. Почти к каждому нужен свой подход.</p><nav class="jump" aria-label="На этой странице"><a href="#new">Новые</a><a href="#old">Старые с новыми привычками</a><a href="#boss">Зомбосс</a><a href="#look">Только новый вид</a></nav>
<h2 id="new">Новые</h2></div><div class="wrap entries">{''.join(ze(z) for z in Z if z[4]=='new')}</div>
<div class="wrap"><h2 id="old">Старые с новыми привычками</h2></div><div class="wrap entries two">{''.join(ze(z) for z in Z if z[4]=='old')}</div>
<div class="wrap boss" id="boss"><div><h2>Зомбосс</h2><p>Финальный бой на уровне 5-10. Робот теперь костяной, у него 50 000 здоровья вместо 40 000, а зовёт он зомби из всех зон: Редактора, Сапёра, Зеркальщика, Садовника и не только.</p>
<p>Каждый раз, когда он теряет треть здоровья, он:</p><ul class="plain"><li>сжигает твоё самое дорогое растение;</li><li>зовёт Командира и Редактора, а во второй раз вместо Редактора Гаргантюа;</li><li>ускоряется: сначала в полтора раза, потом вдвое.</li></ul>
<p><b>Как победить.</b> Не держи всё на одной дорогой дыне. Перед каждой третью здоровья придержи халапеньо для подкреплений и ледяной гриб для огненного шара.</p></div><img src="img/boss.png" alt="Костяной робот Зомбосса" loading="lazy"></div>
<div class="wrap"><h2 id="look">Только новый вид</h2><p>Ведут себя как в оригинале.</p><div class="looks">{look}</div></div>''')

# ---- levels
def lv(L):
    rw='финал' if L==50 else 'бонус игры' if L%5==4 else P[[i for i,x in AFTER.items() if x==L][0]][0]
    i=next((i for i,x in AFTER.items() if x==L),None); r=f'<a href="plants.html#{newid[i]}">{rw}</a>' if i in newid else rw
    if L%5==0: return f'<tr class="sp" data-z=""><th scope="row">{(L-1)//10+1}-{(L-1)%10+1}</th><td>{"" if L==50 else "Особый уровень оригинала: "}{SPECIAL[L]}</td><td class="n"></td><td>{r}</td></tr>'
    zs=[t for t in B.LEVELS[L] if t not in BACKUP]
    c=''.join(f'<a class="chip" href="zombies.html#{BY[t][0] or "gardener"}">{img(BY[t][0]) if BY[t][0] else ""}{BY[t][2]}</a>' for t in zs) or 'только обычные'
    return f'<tr data-z="{" ".join(map(str,zs))}"><th scope="row">{(L-1)//10+1}-{(L-1)%10+1}</th><td><div class="chips">{c}</div></td><td class="n">{B.WAVES[L]}</td><td>{r}</td></tr>'
used=sorted({t for z in B.LEVELS.values() for t in z}-BACKUP,key=lambda t:BY[t][2])
zones=''.join(f'<section class="zone"><h2>{k+1}. {n}</h2><p>{d}</p><div class="scroll"><table class="lv"><thead><tr><th>Уровень</th><th>Кто придёт кроме обычных</th><th class="n">Волны</th><th>Награда</th></tr></thead><tbody>{"".join(lv(L) for L in range(k*10+1,k*10+11))}</tbody></table></div></section>' for k,(n,d) in enumerate(ZONES))
page('levels.html','Уровни','Все 50 уровней мода Overgrave для Plants vs. Zombies: какие зомби придут, сколько волн и какая награда.',f'''
<div class="wrap"><h1>Уровни</h1><p class="lead">Пятьдесят уровней, по десять на зону. Каждый пятый остался особым, как в оригинале.</p>
<p class="filter"><label for="z">Показать уровни, где есть</label> <select id="z"><option value="">любой зомби</option>{''.join(f'<option value="{t}">{BY[t][2]}</option>' for t in used)}</select> <output id="cnt" for="z"></output></p>{zones}</div>''',
'''const s=document.getElementById("z"),o=document.getElementById("cnt"),R=[...document.querySelectorAll("tbody tr")];
function f(){const v=s.value;let n=0;R.forEach(r=>{const k=!v||r.dataset.z.split(" ").includes(v);r.hidden=!k;n+=k});document.querySelectorAll(".zone").forEach(z=>z.hidden=![...z.querySelectorAll("tbody tr")].some(r=>!r.hidden));o.textContent=v?"Найдено: "+n:""}
const q=new URLSearchParams(location.search).get("z");if(q&&[...s.options].some(x=>x.value===q))s.value=q;s.onchange=f;f()''')

# ---- install
page('install.html','Установка','Как установить мод Overgrave на Plants vs. Zombies, обновить и удалить его. Какая версия игры нужна.',f'''
<div class="wrap narrow"><h1>Установка</h1><p class="lead">Нужна своя Plants vs. Zombies, английская версия 1.0.0.1051. Версия Game of the Year из Steam не подойдёт, <a href="#version">вот подробности</a>. Самой игры в установщике нет.</p>
<ol class="steps"><li><p><a class="btn" href="{EXE}">Скачать установщик {VER}</a></p></li><li><p>Запусти его. Если он лежит рядом с игрой, он найдёт её сам. Если нет, укажи папку с игрой.</p></li><li><p>Мод встанет в отдельную папку <b lang="en">PvZ Overgrave</b>. Запускай его ярлыком или файлом <b lang="en">PvZ Overgrave.exe</b>.</p></li></ol>
<h2 id="version">Какая версия игры нужна</h2><p>Самая первая, 2009 года: английская, номер 1.0.0.1051. Мод меняет код игры, поэтому с другими версиями он не работает.</p>
<ul class="plain"><li><b>Подойдёт:</b> старая копия без надписи «Game of the Year», если номер версии совпадает.</li><li><b>Не подойдёт:</b> Game of the Year из Steam, EA App, Epic и Microsoft Store, а также Replanted.</li></ul>
<p>В магазинах сейчас продают только Game of the Year и Replanted. Первую версию выпускали <a href="https://www.pcgamingwiki.com/wiki/Plants_vs._Zombies">на дисках</a>, их можно найти с рук. Бери коробку без «Game of the Year» на обложке и перед покупкой спроси номер версии: он бывает разный.</p>
<p>Проверить номер у своей игры: правой кнопкой по <b lang="en">PlantsVsZombies.exe</b>, «Свойства», вкладка «Подробно». Или просто укажи папку установщику: если версия не та, он скажет и ничего не изменит.</p>
<p>Скачать саму игру здесь нельзя: она платная и принадлежит EA и PopCap.</p>
<h2>Windows ругается на установщик</h2><p>Может появиться окно «Система Windows защитила ваш компьютер»: у установщика нет платной цифровой подписи. Нажми «Подробнее», потом «Выполнить в любом случае».</p>
<h2>Установщик не видит игру</h2><p>Проверь, что в папке лежит <b lang="en">PlantsVsZombies.exe</b> и что он не изменён другим модом. Если установщик пишет про другую версию, посмотри, <a href="#version">какая нужна</a>.</p>
<h2>Обновить мод</h2><p>Закрой игру и запусти новый установщик. Если он сам не нашёл мод, укажи папку мода. Сохранения останутся. Недоигранный уровень начни заново, иначе он пойдёт со старыми волнами.</p>
<h2>Удалить мод</h2><p>Открой установщик, выбери папку мода и нажми «Удалить мод»: он переместится в корзину вместе с сохранениями. Или удали папку <b lang="en">PvZ Overgrave</b> сам. На оригинальной игре это не скажется.</p></div>''')
open(D+'/sitemap.xml','w').write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'+''.join(f'<url><loc>{SITE}{"" if u=="index.html" else u}</loc></url>\n' for u,_ in NAV)+'</urlset>\n')
open(D+'/.nojekyll','w').close(); import shutil; shutil.copy(H+'/../installer/icon.svg',D+'/icon.svg'); shutil.copy(H+'/style.css',D+'/style.css'); print('wiki',VER)
