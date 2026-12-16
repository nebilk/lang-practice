import sqlite3

conn = sqlite3.connect("data/lang-practice.db")
cur = conn.cursor()

deleted = cur.execute("DELETE FROM dialogue_lines WHERE cefr = 'a2'").rowcount
print(f"Silinen A2 satir: {deleted}")

scenario_ids = {}
for row in cur.execute("SELECT id, slug FROM dialogue_scenarios ORDER BY sort_order"):
    scenario_ids[row[1]] = row[0]

def make_lines(dialogue_no, lines):
    result = []
    for i, (speaker, en, tr) in enumerate(lines, 1):
        result.append((dialogue_no, speaker, 'a2', en, tr, i))
    return result

A2 = {
    "sokak": [
        make_lines(1, [
            ("A", "I'm looking for the post office. Do you know where it is?", "Posta aranıyorum. Nerede olduğunu biliyor musunuz?"),
            ("B", "Yes, it's two blocks from here on Main Street.", "Evet, buradan iki blok ana cadde'de."),
            ("A", "Is it open on Saturdays?", "Cumartesi günleri açık mı?"),
            ("B", "Yes, until one o'clock in the afternoon.", "Evet, öğle saat bir'e kadar açık."),
            ("A", "Thank you. I need to send a package.", "Teşekkürler. Bir paket göndermem gerekiyor."),
            ("B", "You can buy stamps and envelopes there.", "Orada pul ve zarf alabilirsiniz."),
            ("A", "Great. How long does delivery take?", "Harika. Teslimat ne kadar sürer?"),
            ("B", "Usually three to five business days.", "Genelde üç beş iş günü sürer."),
        ]),
        make_lines(2, [
            ("A", "I lost my wallet yesterday. Can I report it?", "Dün cüzdanı kaybettim. Bildirim yapabilir miyim?"),
            ("B", "Of course. Where did you lose it?", "Elbette. Nerede kaybettiniz?"),
            ("A", "I think it was in the park near my house.", "Sanırım evimin yanındaki parkta oldu."),
            ("B", "Please describe your wallet.", "Lütfen cüzdanınızı tanımlayın."),
            ("A", "It's brown leather with my ID inside.", "Kahverengi deriden, içinde kimliğim var."),
            ("B", "We'll call you if someone finds it.", "Bulursa sizi ararız."),
            ("A", "Thank you very much.", "Çok teşekkür ederim."),
            ("B", "You're welcome.", "Rica ederim."),
        ]),
        make_lines(3, [
            ("A", "Excuse me, where can I rent a bicycle?", "Affedersiniz, bisiklet kiralayabileceğim yer nerede?"),
            ("B", "There's a shop next to the cinema.", "Sinemanın yanında bir mağaza var."),
            ("A", "How much does it cost per hour?", "Saat başı ne kadar?"),
            ("B", "It's ten lira per hour.", "Saat başı on lira."),
            ("A", "Do I need to show my ID?", "Kimliğimi göstermek zorunda mıyım?"),
            ("B", "Yes, please leave your ID at the counter.", "Evet, lütfen kimliğinizi şalterde bırakın."),
            ("A", "Okay. I'll take it for two hours.", "Tamam. İki saat için alırım."),
            ("B", "Here's your helmet and lock.", "Kask ve kilidiniz buyurun."),
        ]),
        make_lines(4, [
            ("A", "I'd like to send this letter abroad.", "Bu mektubu yurtdışına göndermek istiyorum."),
            ("B", "Do you want airmail or regular post?", "Hava yolu mu, normal posta mı istiyorsunuz?"),
            ("A", "Airmail, please. How much is it?", "Hava yolu, lütfen. Ne kadar?"),
            ("B", "It depends on the weight. Let me weigh it.", "Ağırlığa bağlı. Bir tarayım."),
            ("A", "Okay. Here's the letter.", "Tamam. Mektup buyurun."),
            ("B", "It's twenty-five lira.", "Yirmi beş lira."),
            ("A", "Thank you. When will it arrive?", "Teşekkürler. Ne zaman varır?"),
            ("B", "In about one week.", "Yaklaşık bir haftada."),
        ]),
    ],
    "is": [
        make_lines(1, [
            ("A", "I have a meeting with Mr. Smith at ten.", "Smith Bey ile saat on'da toplantım var."),
            ("B", "The conference room is on the third floor.", "Konferans salonu üçüncü katta."),
            ("A", "Thank you. Is coffee served there?", "Teşekkürler. Orada kahve mi servis edilir?"),
            ("B", "Yes, there's coffee and water.", "Evet, kahve ve su var."),
            ("A", "Great. The meeting should last one hour.", "Harika. Toplantı yaklaşık bir saat sürer."),
            ("B", "I'll let you know when they're ready.", "Hazır oldukları-size haber veririm."),
            ("A", "Perfect. See you then.", "Mükemmel. O zaman görüşürüz."),
            ("B", "Have a good meeting.", "İyi toplantılar dilerim."),
        ]),
        make_lines(2, [
            ("A", "Can I speak to the manager, please?", "Yöneticiyle konuşabilir miyim?"),
            ("B", "He's in a meeting right now. Can I take a message?", "Şu anda toplantıda. Mesaj bırakabilir miyim?"),
            ("A", "Yes. Please tell him John called.", "Evet. John aradığını söyleyin, lütfen."),
            ("B", "What's your phone number?", "Telefon numaranız nedir?"),
            ("A", "It's five five five, one two three four.", "Beş beş beş, bir iki üç dört."),
            ("B", "Okay. I'll give him the message.", "Tamam. Mesajı ona iletirim."),
            ("A", "Thank you. Goodbye.", "Teşekkür ederim. Hoşça kalın."),
            ("B", "Goodbye.", "Hoşça kalın."),
        ]),
        make_lines(3, [
            ("A", "I need to order some office supplies.", "Ofis malzemesi sipariş etmem gerekiyor."),
            ("B", "What do you need exactly?", "Tam olarak ihtiyacınız olan şey neler?"),
            ("A", "Paper, pens, and printer ink.", "Kağıt, kalem ve yazıcı mürecisi."),
            ("B", "I'll place the order today.", "Bugün siparişi veririm."),
            ("A", "When will it arrive?", "Ne zaman gelecek?"),
            ("B", "Probably tomorrow or the day after.", "Muhtemelen yarın veya yarından sonra."),
            ("A", "Thank you very much.", "Çok teşekkür ederim."),
            ("B", "You're welcome.", "Rica ederim."),
        ]),
        make_lines(4, [
            ("A", "I'd like to schedule a vacation next month.", "Ayın birinde tatil planlamak istiyorum."),
            ("B", "Which dates do you have in mind?", "Hangi tarihleri düşünüyorsunuz?"),
            ("A", "From the tenth to the twentieth.", "Onuncu ile yirminci gün arasında."),
            ("B", "Let me check the team calendar.", "Takım takvimine bir bakayım."),
            ("A", "Okay. I'll wait for your reply.", "Tamam. Yanıtınızı beklerim."),
            ("B", "You're approved. Enjoy your vacation.", "Onaylandı. Tatilinizi keyifle geçirin."),
            ("A", "Thank you very much.", "Çok teşekkür ederim."),
            ("B", "You're welcome.", "Rica ederim."),
        ]),
    ],
    "yemek": [
        make_lines(1, [
            ("A", "I'd like to make a reservation for dinner tonight.", "Bu akşam yemeği için rezervasyon yaptırmak istiyorum."),
            ("B", "How many people and at what time?", "Kaç kişi ve saat kaçta?"),
            ("A", "Four people at eight o'clock.", "Dört kişi, sekizde."),
            ("B", "Do you prefer inside or outside seating?", "İçerde mi, dışarıda mı oturmak istersiniz?"),
            ("A", "Outside, please. It's a nice evening.", "Dışarıda, lütfen. Hava güzel."),
            ("B", "Sure. Table four is available.", "Tabii. Dört numara masa müsait."),
            ("A", "Thank you. See you at eight.", "Teşekkürler. Sekizde görüşürüz."),
            ("B", "Have a good evening.", "İyi akşamlar dilerim."),
        ]),
        make_lines(2, [
            ("A", "What do you recommend from the menu?", "Menüden ne tavsiye edersiniz?"),
            ("B", "Our grilled salmon is very popular.", "Izgaralı somunumuz çok popüler."),
            ("A", "Does it come with vegetables?", "Sebzelerle mi geliyor?"),
            ("B", "Yes, with potatoes and carrots.", "Evet, patates ve havuçla birlikte."),
            ("A", "I'll have that, please. And water.", "Bunu alırım, lütfen. Ve su."),
            ("B", "Still or sparkling?", "Sıcak mı gazlı mı?"),
            ("A", "Still water, please.", "Sıcak su, lütfen."),
            ("B", "Coming right up.", "Hemen getiriyorum."),
        ]),
        make_lines(3, [
            ("A", "This food is delicious. Compliments to the chef.", "Bu yemek çok lezzetli. Şefimize selam söyleyin."),
            ("B", "Thank you. I'll tell him.", "Teşekkürler. Onu söylerim."),
            ("A", "Can we have the bill, please?", "Hesabı alabilir miyim?"),
            ("B", "Sure. Would you like to pay by card or cash?", "Tabii. Kartla mı yoksa nakitle mi ödemek istersiniz?"),
            ("A", "By card, please.", "Kartla, lütfen."),
            ("B", "Here's the terminal. Please enter your PIN.", "Terminal buyurun. Şifrenizi girin."),
            ("A", "Done. Thank you.", "Bitti. Teşekkür ederim."),
            ("B", "You're welcome. Come again.", "Rica ederim. Tekrar bekleriz."),
        ]),
        make_lines(4, [
            ("A", "I'd like to order takeout, please.", "Teslimat almak istiyorum, lütfen."),
            ("B", "What would you like to order?", "Ne sipariş vermek istersiniz?"),
            ("A", "Two pizzas and a garlic bread.", "İki pizza ve bir sarımsak ekmeği."),
            ("B", "For delivery or pickup?", "Teslimat mı yoksa almaya mı gideceksiniz?"),
            ("A", "Delivery to my office, please.", "Ofisime teslimat, lütfen."),
            ("B", "What's your address?", "Adresiniz nedir?"),
            ("A", "Main Street, number twenty-five.", "Ana Caddes, yirmi beş numara."),
            ("B", "It'll arrive in forty minutes.", "Kırık dakkada varır."),
        ]),
    ],
    "ulasim": [
        make_lines(1, [
            ("A", "I'd like to buy a monthly pass for the bus.", "Aylık otobüs geçi almak istiyorum."),
            ("B", "Which routes do you use most?", "Hangi hatları en çok kullanıyorsunuz?"),
            ("A", "Number 15 and number 22.", "15 ve 22 numaralı hatlar."),
            ("B", "The monthly pass is eighty lira.", "Aylık geçi seksen lira."),
            ("A", "Okay. I'll take it.", "Tamam. Alırım."),
            ("B", "Please tap your card on the reader.", "Lütfen kartınızı okuyucuya tutturun."),
            ("A", "Here you go.", "Buyurun."),
            ("B", "Thank you. Have a good trip.", "Teşekkür ederim. İyi yolculuklar."),
        ]),
        make_lines(2, [
            ("A", "Excuse me, is this the right platform for the Ankara train?", "Affedersiniz, Ankara treni için doğru peron mu burası?"),
            ("B", "No, the Ankara train is on platform four.", "Hayır, Ankara treninde dört nolu peronda."),
            ("A", "Thank you. What time does it leave?", "Teşekkürler. Ne saatle kalkıyor?"),
            ("B", "It leaves at two fifteen.", "İki on beş'te kalkıyor."),
            ("A", "Is there a dining car on the train?", "Treninde yemek vagonu var mı?"),
            ("B", "Yes, there's a restaurant car.", "Evet, bir restoran vagonu var."),
            ("A", "Great. Thank you for your help.", "Harika. Yardımınız için teşekkürler."),
            ("B", "You're welcome.", "Rica ederim."),
        ]),
        make_lines(3, [
            ("A", "I missed my train. When is the next one?", "Trenimi kaçırdım. Sonrakine ne zaman?"),
            ("B", "The next train leaves at four thirty.", "Sonraki tren dört buçukta kalkıyor."),
            ("A", "Can I use the same ticket?", "Aynı bileti kullanabilir miyim?"),
            ("B", "Yes, your ticket is valid all day.", "Evet, biletiniz gün geçerli."),
            ("A", "Thank you. Where's the waiting area?", "Teşekkürler. Bekleme alanı nerede?"),
            ("B", "It's near platform four.", "Dört nolu peronun yakınında."),
            ("A", "Okay. Thank you.", "Tamam. Teşekkürler."),
            ("B", "You're welcome.", "Rica ederim."),
        ]),
        make_lines(4, [
            ("A", "How much is a ticket to the city center?", "Şehre bir bilet ne kadar?"),
            ("B", "It's seven lira.", "Yedi lira."),
            ("A", "Can I pay by card?", "Kartla ödeyebilir miyim?"),
            ("B", "Yes, or you can pay cash to the driver.", "Evet, veya nakitle şoföre ödeyebilirsiniz."),
            ("A", "I'll pay by card.", "Kartla öderim."),
            ("B", "Here's your ticket and receipt.", "Bilet ve fişiniz buyurun."),
            ("A", "Thank you.", "Teşekkür ederim."),
            ("B", "Next stop is the center.", "Sonraki durak merkez."),
        ]),
    ],
    "gunluk": [
        make_lines(1, [
            ("A", "What time do you usually wake up?", "Genelde saat kaçta uyanıyorsun?"),
            ("B", "I wake up at seven on weekdays.", "Hafta içi yedide uyanıyorum."),
            ("A", "And on weekends?", "Hafta sonları ne oluyor?"),
            ("B", "I sleep until nine or ten.", "Dokuz veya on'a kadar uyuyorum."),
            ("A", "Do you have breakfast in the morning?", "Sabah kahvaltı mı yapıyorsun?"),
            ("B", "Yes, I always have breakfast.", "Evet, her sabah kahvaltı yapıyorum."),
            ("A", "What do you usually eat?", "Genelde neler yiyorsun?"),
            ("B", "Cheese, olives, and tea.", "Peynir, zeytin ve çay."),
        ]),
        make_lines(2, [
            ("A", "I'm going shopping this afternoon.", "Bu öğleden sonra alışverişe gidiyorum."),
            ("B", "Where are you going?", "Nereye gidiyorsun?"),
            ("A", "To the shopping mall.", "Alışveriş merkezine."),
            ("B", "Can I come with you?", "Seninle gelebilir miyim?"),
            ("A", "Of course. Let's meet at two.", "Elbette. İki'de buluşalım."),
            ("B", "Okay. I'll be at the entrance.", "Tamam. Girişte olurum."),
            ("A", "Great. See you there.", "Harika. Orada görüşürüz."),
            ("B", "See you.", "Görüşürüz."),
        ]),
        make_lines(3, [
            ("A", "What did you do last weekend?", "Geçen hafta sonu ne yaptın?"),
            ("B", "I went to the seaside with my family.", "Ailemle denize gittim."),
            ("A", "That sounds nice. How was the weather?", "İyi geliyor. Hava nasıldı?"),
            ("B", "It was sunny and warm.", "Güneşli ve sıcaktı."),
            ("A", "Did you swim in the sea?", "Denizde yüzdün mü?"),
            ("B", "Yes, the water was warm.", "Evet, su sıcaktı."),
            ("A", "I wish I could go too.", "Ben de gidebilseydim isterdim."),
            ("B", "Let's go together next time.", "Bir sonrakide birlikte gidelim."),
        ]),
        make_lines(4, [
            ("A", "I'm cooking dinner tonight. Want to come?", "Bu akşam yemek yapıyorum. Gelmek ister misin?"),
            ("B", "Sure. What are you making?", "Tabii. Ne yapıyorsun?"),
            ("A", "I'm making spaghetti with tomato sauce.", "Domates soslu spagetti yapıyorum."),
            ("B", "That sounds delicious. What time should I come?", "Lezzetli geliyor. Saat kaçta gelmeliyim?"),
            ("A", "Come at seven o'clock.", "Yedide gel."),
            ("B", "Okay. Should I bring anything?", "Tamam. Birşey mi getirmeliyim?"),
            ("A", "Just bring yourself.", "Sadece sen gel yeterli."),
            ("B", "Great. See you at seven.", "Harika. Yedide görüşürüz."),
        ]),
    ],
    "sohbet": [
        make_lines(1, [
            ("A", "Hi! Long time no see. How have you been?", "Merhaba! Uzun oldu nasılsın?"),
            ("B", "Hi! I've been good. How about you?", "Merhaba! İyiyim. Sen nasılsın?"),
            ("A", "I'm fine. I started a new job last month.", "İyiyim. Ayın başında yeni bir işe başladım."),
            ("B", "Really? What do you do?", "Gerçekten? Ne iş yapıyorsun?"),
            ("A", "I work as a graphic designer.", "Grafik tasarımcı olarak çalışıyorum."),
            ("B", "That's interesting. Do you like it?", "İlginç. Beğeniyor musun?"),
            ("A", "Yes, it's very creative work.", "Evet, çok yaratıcı bir iş."),
            ("B", "I'm happy for you.", "Sizin için mutluyum."),
        ]),
        make_lines(2, [
            ("A", "What are you doing this evening?", "Bu akşam ne yapıyorsun?"),
            ("B", "I'm going to the cinema with friends.", "Arkadaşlarla sinemeye gidiyorum."),
            ("A", "What movie are you watching?", "Hangi filmi izliyorsun?"),
            ("B", "A new action movie. It looks exciting.", "Yeni bir aksiyon filmi. Heyecanlı görünüyor."),
            ("A", "Can I join you?", "Seninle gelebilir miyim?"),
            ("B", "Of course! More people is better.", "Elbette! Daha çok kişi daha iyi."),
            ("A", "Great. What time does it start?", "Harika. Kaçta başlıyor?"),
            ("B", "It starts at eight thirty.", "Sekiz buçukta başlıyor."),
        ]),
        make_lines(3, [
            ("A", "Do you like learning languages?", "Dil öğrenmeyi seviyor musun?"),
            ("B", "Yes, I'm learning English and Spanish.", "Evet, İngilizce ve İspanyolca öğreniyorum."),
            ("A", "That's great. How long have you been studying?", "Harika. Ne zamandır çalışıyorsun?"),
            ("B", "I've been studying English for two years.", "İki yıldır İngilizce çalışıyorum."),
            ("A", "Your English is very good.", "İngilizcen çok iyi."),
            ("B", "Thank you. I practice every day.", "Teşekkürler. Her gün pratik yapıyorum."),
            ("A", "That's the best way to learn.", "Öğrenmenin en iyi yolu bu."),
            ("B", "I agree. Keep practicing.", "Katılıyorum. Pratiğe devam et."),
        ]),
        make_lines(4, [
            ("A", "Have you seen the new shopping mall?", "Yeni alışveriş merkezini gördün mü?"),
            ("B", "Yes, I went there last week.", "Evet, geçen hafta gittim."),
            ("A", "What do you think of it?", "Hakkında ne düşünüyorsun?"),
            ("B", "It's big and modern. Many stores and restaurants.", "Büyük ve modern. Çok mağaza ve restoran var."),
            ("A", "Is there a cinema there too?", "Orada da sinema var mı?"),
            ("B", "Yes, there's a big cinema.", "Evet, büyük bir sinema var."),
            ("A", "Let's go there this weekend.", "Bu hafta sonu oraya gidelim."),
            ("B", "Sounds like a plan. I'm in.", "Bir plan gibi. Katılıyorum."),
        ]),
    ],
    "restoran": [
        make_lines(1, [
            ("A", "I'd like to order food for delivery, please.", "Yemek siparişi vermek istiyorum, lütfen."),
            ("B", "What would you like to order?", "Ne sipariş vermek istersiniz?"),
            ("A", "A large pizza and a salad.", "Büyük bir pizza ve bir salata."),
            ("B", "What toppings on the pizza?", "Pizzada hangi malzemeler?"),
            ("A", "Mushrooms and cheese, please.", "Mantar ve peynir, lütfen."),
            ("B", "Would you like a drink with that?", "Yanında bir içecek ister misiniz?"),
            ("A", "Yes, a bottle of water.", "Evet, bir şişe su."),
            ("B", "Your order will arrive in thirty minutes.", "Siparişiniz otuz dakikada gelecek."),
        ]),
        make_lines(2, [
            ("A", "Is this dish spicy?", "Bu yemek acı mı?"),
            ("B", "Yes, it's quite spicy.", "Evet, oldukça acı."),
            ("A", "Can you make it less spicy?", "Daha az acı yapabilir misiniz?"),
            ("B", "Sure. I'll tell the chef.", "Tabii. Şefimize söylerim."),
            ("A", "Thank you. Also, is there nuts in it?", "Teşekkürler. Ayrıca içinde fındık var mı?"),
            ("B", "No, there are no nuts.", "Hayır, fındık yok."),
            ("A", "Good. I have a nut allergy.", "İyi. Fındık alerjim var."),
            ("B", "Understood. I'll be careful.", "Anlaşıldı. Dikkat ederim."),
        ]),
        make_lines(3, [
            ("A", "I'd like to book a table for tomorrow night.", "Yarın akşam için bir masa rezerve etmek istiyorum."),
            ("B", "How many people?", "Kaç kişi?"),
            ("A", "Six people at seven o'clock.", "Altı kişi, yedide."),
            ("B", "Do you have a preference for seating?", "Oturma tercihiniz var mı?"),
            ("A", "A quiet corner table, please.", "Sessiz bir köşe masası, lütfen."),
            ("B", "Sure. Under your name, please.", "Tabii. Adınız üzerinden, lütfen."),
            ("A", "It's under Maria.", "Maria üzerindedir."),
            ("B", "Confirmed. See you tomorrow.", "Onaylandı. Yarın görüşürüz."),
        ]),
        make_lines(4, [
            ("A", "Can I see the dessert menu, please?", "Tatli menüsünü görebilir miyim?"),
            ("B", "Of course. Here it is.", "Elbette. Buyurun."),
            ("A", "What do you recommend?", "Ne tavsiye edersiniz?"),
            ("B", "Our chocolate cake is very popular.", "Çikolatalı pastamız çok popüler."),
            ("A", "I'll have that with coffee, please.", "Kahveyle birlikte alırım, lütfen."),
            ("B", "Espresso or cappuccino?", "Espresso mı, kapücino mu?"),
            ("A", "Cappuccino, please.", "Kapücino, lütfen."),
            ("B", "Coming right up.", "Hemen getiriyorum."),
        ]),
    ],
    "otel": [
        make_lines(1, [
            ("A", "I have a reservation under the name Smith.", "Smith adıyla bir rezervasyonum var."),
            ("B", "Let me check. How many nights?", "Bir bakayım. Kaç gece?"),
            ("A", "Three nights, from Friday to Monday.", "Üç gece, Cuma ile Pazartesi arasında."),
            ("B", "I found it. A double room with breakfast.", "Buldum. Kahvaltı dahil çift kişilik oda."),
            ("A", "That's correct. Can I have an early check-in?", "Doğru. Erken giriş yapabilir miyim?"),
            ("B", "Check-in is at two o'clock.", "Giriş iki saatlerde."),
            ("A", "Can I leave my bags here until then?", "O zamana kadar çantalarımı burada bırakabilir miyim?"),
            ("B", "Of course. We'll keep them safe.", "Elbette. Güvende tutarız."),
        ]),
        make_lines(2, [
            ("A", "Is breakfast included in the room price?", "Kahvaltı oda fiyatına mı dahil?"),
            ("B", "Yes, breakfast is served from seven to ten.", "Evet, kahvaltı yedi ile on arasında servis edilir."),
            ("A", "Where is the breakfast room?", "Kahvaltı odası nerede?"),
            ("B", "It's on the ground floor, to the left.", "Zemin katta, sola."),
            ("A", "Thank you. What time is check-out?", "Teşekkürler. Çıkış saati kaç?"),
            ("B", "Check-out is at eleven o'clock.", "Çıkış on birde."),
            ("A", "Okay. Thank you.", "Tamam. Teşekkür ederim."),
            ("B", "You're welcome.", "Rica ederim."),
        ]),
        make_lines(3, [
            ("A", "The Wi-Fi in my room isn't working.", "Odamdaki Wi-Fi çalışmıyor."),
            ("B", "I'm sorry about that. Let me reset it.", "Özür dileriz. Bir sıfırlayayım."),
            ("A", "What's the password?", "Şifre nedir?"),
            ("B", "The password is on the card in your room.", "Şifre odanızdaki kartta yazıyor."),
            ("A", "Okay. I'll check it.", "Tamam. Bakayım."),
            ("B", "If it still doesn't work, call the front desk.", "Hala çalışmazsa resepsyonu arayın."),
            ("A", "Thank you for your help.", "Yardımınız için teşekkürler."),
            ("B", "You're welcome.", "Rica ederim."),
        ]),
        make_lines(4, [
            ("A", "I'd like to extend my stay by two more days.", "Konaklamamı iki gün daha uzatmak istiyorum."),
            ("B", "Let me check availability for those dates.", "Bu tarihler için müsakiriyete bir bakayım."),
            ("A", "I need to stay until Sunday.", "Pazar gününe kadar kalmam gerekiyor."),
            ("B", "Good news. We can extend your reservation.", "İyi haber. Rezervasyonunuzu uzatabiliriz."),
            ("A", "Will the price stay the same?", "Fiyat aynı mı kalacak?"),
            ("B", "Yes, same rate per night.", "Evet, aynı gece fiyatı."),
            ("A", "Great. Please go ahead.", "Harika. Lütfen işlemi gerçekleştirin."),
            ("B", "Done. Your new checkout is Sunday.", "Bitti. Yeni çıkış tarihiniz Pazar."),
        ]),
    ],
}

inserted = 0
for slug, dialogues in A2.items():
    scenario_id = scenario_ids[slug]
    for dialogue_group in dialogues:
        for dialogue_no, speaker, cefr, en, tr, line_order in dialogue_group:
            cur.execute(
                "INSERT INTO dialogue_lines (scenario_id, dialogue_no, speaker, cefr, en, tr, line_order) VALUES (?, ?, ?, 'a2', ?, ?, ?)",
                (scenario_id, dialogue_no, speaker, en, tr, line_order),
            )
            inserted += 1

conn.commit()

print()
print("=== A2 Senaryo bazli durum ===")
total = 0
for slug, scenario_id in scenario_ids.items():
    count = cur.execute("SELECT COUNT(*) FROM dialogue_lines WHERE scenario_id = ? AND cefr = 'a2'", (scenario_id,)).fetchone()[0]
    groups = cur.execute("SELECT COUNT(DISTINCT dialogue_no) FROM dialogue_lines WHERE scenario_id = ? AND cefr = 'a2'", (scenario_id,)).fetchone()[0]
    total += count
    print(f"  {slug} (id={scenario_id}): {count} A2 cumle, {groups} diyalog grubu")

print(f"\nToplam A2 cumle: {total} (8 senaryo x 4 diyalog x 8 cumle = 256)")
print(f"Eklenen satir: {inserted}")

conn.close()