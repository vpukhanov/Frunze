// The way IDs match the installed Unity anchors. Views and their real-world
// sources are shared with the gallery in tools/architecture/review/views.js.
const sites = [
  [99779099, "Фрунзе, 45", "Роза ветров", "roza vestibule counter45 pharmacy lower2 upper45 rooftop45"],
  [94511643, "Фрунзе, 47", "Башня на проспекте", "tower47 loggias entry47"],
  [95867670, "Фрунзе, 49", "Квартиры", "block49 balcony49 door49"],
  [95867655, "Фрунзе, 49 к2", "Угол магазина", "ozon parcel49 wing49 long49"],
  [94511646, "Фрунзе, 51", "Фасад со стороны проспекта", "south51 tiles entry51"],
  [95867646, "Фрунзе, 51 к2", "Кирпичный жилой дом", "masonry"],
  [95867668, "Фрунзе, 51 к3", "Двор", "court"],
  [118481774, "Фрунзе, 51 к4", "Шиномонтаж", "tyres tyres6 tyrewall washer"],
  [95867660, "Фрунзе, 53", "Жильё и магазины", "avenue entry pickup deck lift"],
  [95867619, "Фрунзе · ТП-848", "Подстанция", "utilities"],
  [95867635, "Фрунзе · Хозпостройка", "Служебный двор", "workyard utilities"],
  [938592047, "Фрунзе · Южный киоск", "Рынок со стороны улицы", "counter kiosks"],
  [938592048, "Фрунзе · Средний киоск", "Рынок со стороны улицы", "roller kiosks"],
  [938592049, "Фрунзе · Северный киоск", "Рынок со стороны улицы", "lowstall kiosks"],
  [894952980, "Фрунзе, 56В", "ПиццаФабрика", "restaurant pizzanorth seating dining kitchen"],
  [1495438872, "Фрунзе, 56Г", "Клиника и цветочный магазин", "clinicview petals label brickwork cooling"],
  [481261831, "Фрунзе, 56Д", "Лента", "doors tram lockers merchandise sign racks"],
  [364446968, "Фрунзе, 56И", "Ремонтные боксы", "four reception"],
  [94511642, "Ильинская, 30", "Жилой двор", "balconies gable"],
  [103101946, "Ильинская, 19", "Уличный фасад", "parapet"],
  [109972592, "Ильинский пер., 21", "Квартиры", "lane21 laneentry"],
  [95867627, "Ильинский пер., 25", "Пункт выдачи", "lane25 packages pickuproof"],
  [169317900, "Лескова, 21", "Жилая башня", "tall21 base21"],
  [95867597, "Лескова, 23 · Запад", "Короткое крыло", "west23 street23"],
  [95867575, "Лескова, 23 · Восток", "Длинное крыло", "east23 entry23"],
  [920041902, "Лескова · Стройка", "Недостроенный дом", "building skeleton eastfront eastport worksfence mast hut"],
  [95867592, "Лескова · ТП-849", "Подстанция", "tp849"],
  [95867617, "Лескова · Хозпостройка", "Длинная хозпостройка", "longroom"],
  [432077750, "Лескова, 23А", "Wildberries", "shop23a services"],
  [95867673, "Лебедевская, 24", "Жилой дом", "flat24 entry24"],
  [109830384, "Лебедевская · ГРП-68", "Газорегуляторный пункт", "utility68"],
  [95867595, "Лебедевская, 26", "Детский сад № 99", "garden99 class99"],
  [95867666, "Лебедевская, 26 · Пристройка", "Хозяйственное крыло", "wing99"],
  [95867607, "Ярославская, 33А", "Шинко", "shinko yard bay shinkoin"],
  [95867625, "Дунайка · Насосная станция", "Круглое техническое здание", "pump"]
]

// These five meshes come directly from the main survey catalog.
export const platformSites = [
  [169317857, "Фрунзе, 43/30", "ТЦ Лес", "lescentre lesdoors"],
  [95867642, "Фрунзе, 45А", "Камелия", "flowers ramp45"],
  [94511645, "Лескова, 28", "Четыре лестничные башни", "les28 lifts28"],
  [94687310, "Фрунзе, 41", "Три секции уступами", "rose41 crown41"],
  [837349635, "Фрунзе, 54Б", "Волга парк", "volga54 end54"]
]

export const byWay = new Map(sites.concat(platformSites).map(([id,name,detail,views])=>
  [id,{id,name,detail,views:views.split(' ')}]))
