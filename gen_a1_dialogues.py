import sqlite3

conn = sqlite3.connect("data/lang-practice.db")
cur = conn.cursor()

deleted = cur.execute("DELETE FROM dialogue_lines WHERE cefr = 'a1'").rowcount
print(f"Silinen A1 satir: {deleted}")

scenario_ids = {}
for row in cur.execute("SELECT id, slug FROM dialogue_scenarios ORDER BY sort_order"):
    scenario_ids[row[1]] = row[0]

def make_lines(dialogue_no, lines):
    result = []
    for i, (speaker, en, tr) in enumerate(lines, 1):
        result.append((dialogue_no, speaker, 'a1', en, tr, i))
    return result

A1 = {
    "sokak": [
        make_lines(1, [
            ("A", "Excuse me, where is the bus stop?", "Affedersiniz, otobüs durağı nerede?"),
            ("B", "Go straight, it's on the right corner.", "Düz gidin, sağdaki köşede."),
            ("A", "Is it far from here?", "Buradan uzak mı?"),
            ("B", "No, just a two-minute walk.", "Hayır, yürüyerek sadece iki dakika."),
            ("A", "Thank you. Where can I buy a ticket?", "Teşekkür ederim. Bilet nereden alabilirim?"),
            ("B", "You can buy it from the machine.", "Makineden alabilirsiniz."),
            ("A", "Great. Have a good day!", "Harika. İyi günler!"),
            ("B", "You too. Good luck!", "Siz de. İyi şanslar!"),
        ]),
        make_lines(2, [
            ("A", "Can you help me find the pharmacy?", "Eczaneyi bulmama yardımcı olur musunuz?"),
            ("B", "Of course. Go two blocks and turn left.", "Elbette. İki blok gidin ve sola dönün."),
            ("A", "Is it open on Sundays?", "Pazar günleri açık mı?"),
            ("B", "Yes, but it closes early in the evening.", "Evet, ama akşama erken kapanıyor."),
            ("A", "Is there a bank nearby?", "Yakında bir banka var mı?"),
            ("B", "There's one across from the pharmacy.", "Eczanenin karşısında bir tane var."),
            ("A", "That's very helpful. Thank you very much.", "Çok işime yarar. Çok teşekkürler."),
            ("B", "You're welcome. Have a good day.", "Rica ederim. İyi günler."),
        ]),
        make_lines(3, [
            ("A", "Can you call a taxi?", "Taksi çağırabilir misiniz?"),
            ("B", "Sure. It'll be here in five minutes.", "Tabii. Beş dakikada geliyor."),
            ("A", "I want to go to the airport.", "Havaalanına gitmek istiyorum."),
            ("B", "It takes about ten minutes.", "Yaklaşık on dakika sürer."),
            ("A", "How much is the fare?", "Ücret ne kadar?"),
            ("B", "Twenty-five lira.", "Yirmi beş lira."),
            ("A", "Okay, please call it now.", "Kabul ediyorum, şimdi çağırabilir misiniz?"),
            ("B", "Of course, I'm calling right now.", "Elbette, hemen arıyorum."),
        ]),
        make_lines(4, [
            ("A", "How can I find the museum?", "Müzeyi nasıl bulabilirim?"),
            ("B", "Walk towards the city.", "Şehre doğru yürüyün."),
            ("A", "How long does it take?", "Ne kadar sürer?"),
            ("B", "It's a ten-minute walk.", "On dakikalık bir yürüyüş."),
            ("A", "Do I need a map?", "Harita gerekecek mi?"),
            ("B", "No, the signs are enough.", "Hayır, işaretler yeterli."),
            ("A", "Thank you, you were very helpful.", "Teşekkürler, çok yardımcı oldunuz."),
            ("B", "You're welcome. Have a good trip.", "Rica ederim. İyi geziler."),
        ]),
    ],
    "is": [
        make_lines(1, [
            ("A", "Hello, I'm the new employee.", "Merhaba, ben yeni çalışanıyım."),
            ("B", "Welcome. Welcome aboard.", "Hoş geldiniz. Size hoş geldin dedik."),
            ("A", "Thank you. Where is the office?", "Teşekkürler. Ofis nerede?"),
            ("B", "At the door on the right.", "Sağdaki kapıda."),
            ("A", "Can I see the manager?", "Patroni görebilir miyim?"),
            ("B", "He's in a meeting right now.", "Şu anda toplantıda."),
            ("A", "I understand, I'll come later.", "Anlıyorum, sonra geleceğim."),
            ("B", "Of course. Good work.", "Tabii. İyi çalışmalar."),
        ]),
        make_lines(2, [
            ("A", "What time does the meeting start?", "Toplantı kaçta başlıyor?"),
            ("B", "At twelve in the conference room.", "On iki'te konferans salonunda."),
            ("A", "Can I join?", "Katılabilir miyim?"),
            ("B", "Of course, we're expecting you.", "Elbette, sizi bekliyoruz."),
            ("A", "Should I bring my notebook?", "Not defterimi alayım mı?"),
            ("B", "You can, if needed.", "Alabilirsiniz, gerekirse."),
            ("A", "Okay, we'll meet there.", "Tamam, orada buluşuruz."),
            ("B", "See you.", "Görüşürüz."),
        ]),
        make_lines(3, [
            ("A", "Can I have a coffee break?", "Kahve molası alabilir miyim?"),
            ("B", "Sure, coffee break is at two.", "Tabii, mola saati iki'de."),
            ("A", "Where is the coffee?", "Nerede kahve var?"),
            ("B", "In the kitchen, on the left.", "Mutfakta, solda."),
            ("A", "I need sugar. Is there milk?", "Şeker lazım, süt var mı?"),
            ("B", "Yes, on the table.", "Var, masada."),
            ("A", "Thank you.", "Teşekkür ederim."),
            ("B", "You're welcome. Good work.", "Rica ederim. İyi çalışmalar."),
        ]),
        make_lines(4, [
            ("A", "When is the salary paid?", "Maaş ödemesi ne zaman?"),
            ("B", "It's paid on the fifth.", "Ayın beşinde ödenir."),
            ("A", "It hasn't arrived yet. Why?", "Henüz gelmedi. Neden?"),
            ("B", "There might be a bank delay.", "Bankada gecikme olabilir."),
            ("A", "Can I speak to HR?", "İnsan kaynaklarıyla görüşebilir miyim?"),
            ("B", "Of course. The office is on the second floor.", "Tabii. Ofisi ikinci katta."),
            ("A", "Thank you. I'll check.", "Teşekkür ederim. Bakayım."),
            ("B", "You're welcome. Have a good day.", "Rica ederim. İyi günler."),
        ]),
    ],
    "yemek": [
        make_lines(1, [
            ("A", "Hello. I'd like a table.", "Merhaba. Bir masa istiyorum."),
            ("B", "How many people?", "Kişi sayısı kaç?"),
            ("A", "For two people.", "İki kişi için."),
            ("B", "Would you like by the window?", "Pencereye mi istersiniz?"),
            ("A", "Yes, by the window.", "Evet, pencere yanında."),
            ("B", "I'll bring the menu.", "Menüyü getiriyorum."),
            ("A", "Thank you.", "Teşekkür ederim."),
            ("B", "You're welcome. Have a good day.", "Rica ederim. İyi günler."),
        ]),
        make_lines(2, [
            ("A", "What is today's special?", "Bugünün özel yemeği nedir?"),
            ("B", "Izmir köfte and salad.", "Izmir köfte ve salata."),
            ("A", "Is the drink included?", "İçecek dahil mi?"),
            ("B", "No, it's paid separately.", "Hayır, ayrı ödenir."),
            ("A", "I'd like a hot drink.", "Sıcak bir içecek istiyorum."),
            ("B", "Tea or coffee?", "Çay mı kahve mı?"),
            ("A", "I'd like tea, thank you.", "Çay istiyorum, teşekkürler."),
            ("B", "I'll bring it right away.", "Hemen getiriyorum."),
        ]),
        make_lines(3, [
            ("A", "The bill, please.", "Hesap, lütfen."),
            ("B", "By credit card?", "Kredi kartıyla mı?"),
            ("A", "Yes, credit card.", "Evet, kredi kartı."),
            ("B", "Can you tap your card?", "Kartınızı okutabilir misiniz?"),
            ("A", "Sure. Here.", "Tabii. Buyurun."),
            ("B", "Please enter your PIN.", "Şifrenizi girin, lütfen."),
            ("A", "Done. Transaction complete.", "Tamam. İşlem bitti."),
            ("B", "Have a good day.", "İyi günler dileriz."),
        ]),
        make_lines(4, [
            ("A", "Can you pack this food?", "Bu yemeği paketleyebilir misiniz?"),
            ("B", "Of course. I'll pack it now.", "Tabii. Hemen paketlerim."),
            ("A", "Can I also get tea?", "Çay da alabilir miyim?"),
            ("B", "Of course. A glass of tea.", "Elbette. Bir bardak çay."),
            ("A", "How much in total?", "Toplam ne kadar?"),
            ("B", "Fifty-eight lira.", "Elli sekiz lira."),
            ("A", "Here you go. Thank you.", "Buyurun. Teşekkürler."),
            ("B", "You're welcome. Enjoy your meal.", "Rica ederim. Afiyet olsun."),
        ]),
    ],
    "ulasim": [
        make_lines(1, [
            ("A", "Excuse me. Where is the bus stop?", "Affedersiniz. Otobüs durağı nerede?"),
            ("B", "Go straight. On the left.", "Düz gidin. Sola."),
            ("A", "Which bus comes here?", "Hangi otobüs buraya gelir?"),
            ("B", "Number 15 comes.", "Numara 15 gelir."),
            ("A", "Where can I buy a ticket?", "Bilet nereden alabilirim?"),
            ("B", "You can buy it from the driver.", "Sürücüsünden alabilirsiniz."),
            ("A", "Thank you.", "Teşekkür ederim."),
            ("B", "You're welcome. Have a good trip.", "Rica ederim. İyi yolculuklar."),
        ]),
        make_lines(2, [
            ("A", "Which platform is the train?", "Tren peronu kaçta?"),
            ("B", "On the second floor. On the left.", "İkinci katta. Sola."),
            ("A", "What time does the train depart?", "Tren saat kaçta kalkıyor?"),
            ("B", "It departs at three.", "On üçte kalkıyor."),
            ("A", "What if I'm late?", "Geç kalırsam ne olur?"),
            ("B", "You can take the next one.", "Sonrakine binbilirsiniz."),
            ("A", "Thank you.", "Teşekkür ederim."),
            ("B", "You're welcome. Have a good trip.", "Rica ederim. İyi yolculuklar."),
        ]),
        make_lines(3, [
            ("A", "Can you call a taxi?", "Taksi çağırabilir misiniz?"),
            ("B", "Sure. It'll be here in five minutes.", "Tabii. Beş dakikada geliyor."),
            ("A", "I want to go to the center.", "Merkeze gitmek istiyorum."),
            ("B", "It takes about ten minutes.", "Yaklaşık on dakika sürer."),
            ("A", "How much is the fare?", "Ücret ne kadar?"),
            ("B", "Fifteen lira.", "On beş lira."),
            ("A", "Okay. Please call now.", "Tamam. Şimdi aramanızı rica ederim."),
            ("B", "Of course. Calling.", "Elbette. Arıyorum."),
        ]),
        make_lines(4, [
            ("A", "Can I buy a ticket?", "Bilet alabilir miyim?"),
            ("B", "Where are you going?", "Nereye gidiyorsunuz?"),
            ("A", "To Ankara.", "Ankara'ya."),
            ("B", "One way or round trip?", "Tek yön mü, dönüş mü?"),
            ("A", "One way.", "Tek yön."),
            ("B", "One hundred fifty lira.", "Yüz elli lira."),
            ("A", "Here you go. Thank you.", "Buyurun. Teşekkür ederim."),
            ("B", "You're welcome. Have a good trip.", "Rica ederim. İyi yolculuklar."),
        ]),
    ],
    "gunluk": [
        make_lines(1, [
            ("A", "Good morning. How are you?", "Günaydın. Nasılsın?"),
            ("B", "Fine. Thank you. And you?", "İyiyim. Teşekkürler. Sen?"),
            ("A", "I'm fine too.", "Ben de iyiyim."),
            ("B", "What are you doing today?", "Bugün ne yapıyorsun?"),
            ("A", "I'm going shopping.", "Alışverişe gidiyorum."),
            ("B", "I'll come with you too.", "Ben de seninle geliyorum."),
            ("A", "Great. Let's go together.", "Harika. Birlikte gidelim."),
            ("B", "Okay. I'm ready.", "Tamam. Hazırım."),
        ]),
        make_lines(2, [
            ("A", "How much is this apple?", "Bu elma kaç para?"),
            ("B", "Eight lira per kilo.", "Kilo sekiz lira."),
            ("A", "Can you give me one kilo?", "Bir kilo verir misiniz?"),
            ("B", "Here you go. Fresh apples.", "Buyurun. Taze elmalar."),
            ("A", "Thank you.", "Teşekkür ederim."),
            ("B", "Do you want anything else?", "Başka bir şey ister misiniz?"),
            ("A", "No. That's enough.", "Hayır. Yeterli."),
            ("B", "You're welcome. Have a good day.", "Rica ederim. İyi günler."),
        ]),
        make_lines(3, [
            ("A", "Where shall we meet?", "Nerede buluşalım?"),
            ("B", "At the café. At three o'clock.", "Kafede. Saat üçte."),
            ("A", "Okay. I'll wait there.", "Tamam. Orada bekliyorum."),
            ("B", "Please don't be late.", "Lütfen geç kalmayın."),
            ("A", "How late can I be?", "Kaç dakika geç olabilirim?"),
            ("B", "About ten minutes.", "Yaklaşık on dakika."),
            ("A", "See you.", "Görüşürüz."),
            ("B", "See you. Have a good day.", "Görüşürüz. İyi günler."),
        ]),
        make_lines(4, [
            ("A", "What shall we have for dinner?", "Akşam yemeği ne olsun?"),
            ("B", "I want pasta.", "Makarna istiyorum."),
            ("A", "With sauce or plain?", "Soslu mu, sade mi?"),
            ("B", "With tomato sauce.", "Domates soslu."),
            ("A", "Shall we add salad?", "Salata ekleyelim mi?"),
            ("B", "Yes. Green salad.", "Evet. Yeşil salata."),
            ("A", "I'm making it now.", "Şimdi yapıyorum."),
            ("B", "Thank you. I was hungry.", "Teşekkür ederim. Acıktım."),
        ]),
    ],
    "sohbet": [
        make_lines(1, [
            ("A", "Hello. How's it going?", "Merhaba. Nasıl gidiyor?"),
            ("B", "I'm very well. How are you?", "Çok iyiyim. Sen nasılsın?"),
            ("A", "I'm fine. I have work.", "İyiyim. İşim var."),
            ("B", "Where do you work?", "Nerede çalışıyorsun?"),
            ("A", "I work in an office.", "Bir ofiste çalışıyorum."),
            ("B", "What do you do?", "Ne iş yapıyorsun?"),
            ("A", "I'm a customer service representative.", "Müşteri temsilcisiym."),
            ("B", "That's an interesting job.", "İlginç bir meslek."),
        ]),
        make_lines(2, [
            ("A", "What will you do this weekend?", "Hafta sonu ne yapacaksın?"),
            ("B", "I'm going to the beach.", "Denize gidiyorum."),
            ("A", "Who are you going with?", "Kimle gidiyorsun?"),
            ("B", "With my family.", "Ailemle birlikte."),
            ("A", "How long?", "Ne kadar süre?"),
            ("B", "Two nights.", "İki gece."),
            ("A", "Great plan.", "Harika bir plan."),
            ("B", "Thank you. Have a good weekend.", "Teşekkürler. İyi hafta sonu."),
        ]),
        make_lines(3, [
            ("A", "How's the weather today?", "Bugün hava nasıl?"),
            ("B", "Sunny and hot.", "Güneşli ve sıcak."),
            ("A", "Will it rain tomorrow?", "Yarın yağmur yağacak mı?"),
            ("B", "Light rain is possible.", "Hafif yağmur olabilir."),
            ("A", "Should I take an umbrella?", "Şemsiye mi almalıyım?"),
            ("B", "You can. If needed.", "Alabilirsiniz. Gerekirse."),
            ("A", "Thank you.", "Teşekkür ederim."),
            ("B", "You're welcome. Have a good day.", "Rica ederim. İyi günler."),
        ]),
        make_lines(4, [
            ("A", "Can you recommend a film?", "Bir film önerir misiniz?"),
            ("B", "Watch a comedy.", "Bir komedi izleyin."),
            ("A", "Which film?", "Hangi film?"),
            ("B", "The new comedy is very good.", "Yeni komedi çok iyi."),
            ("A", "Where is it playing?", "Nerede oynuyor?"),
            ("B", "At the cinema. Keskinoğlu.", "Sinemada. Keskinoğlu."),
            ("A", "Are there tickets?", "Bilet var mı?"),
            ("B", "Yes. You can buy online.", "Evet. Online alabilirsiniz."),
        ]),
    ],
    "restoran": [
        make_lines(1, [
            ("A", "Hello. I have a reservation.", "Merhaba. Rezervasyonum var."),
            ("B", "What is your name?", "İsminiz nedir?"),
            ("A", "My name is Ahmet.", "İsimim Ahmet."),
            ("B", "Excuse me. You're not on the list.", "Affedersiniz. Listede yok."),
            ("A", "I made it by phone.", "Telefonla yaptım."),
            ("B", "You can sit somewhere.", "Bir yere oturabilirsiniz."),
            ("A", "Thank you.", "Teşekkür ederim."),
            ("B", "You're welcome. Enjoy your meal.", "Rica ederim. Afiyet olsun."),
        ]),
        make_lines(2, [
            ("A", "I'd like to see the menu.", "Menüyü görmek istiyorum."),
            ("B", "Here. The menu is here.", "Buyurun. Menü burada."),
            ("A", "Do you have a recommended dish?", "Tavsiye edeceğiniz bir yemek var mı?"),
            ("B", "Izmir köfte is very delicious.", "Izmir köfte çok lezzetli."),
            ("A", "Can I have one?", "Bir tane alabilir miyim?"),
            ("B", "Would you like salad?", "Salata ister misiniz?"),
            ("A", "Yes. Green salad.", "Evet. Yeşil salata."),
            ("B", "I'll bring it right away.", "Hemen getiriyorum."),
        ]),
        make_lines(3, [
            ("A", "The bill, please.", "Hesap, lütfen."),
            ("B", "Cash or credit card?", "Nakit mı, kredi kartı mı?"),
            ("A", "Credit card.", "Kredi kartı."),
            ("B", "Can you tap your card?", "Kartınızı okutabilir misiniz?"),
            ("A", "Sure. Here.", "Tabii. Buyurun."),
            ("B", "Please enter your PIN.", "Şifrenizi girin."),
            ("A", "Done. Transaction complete.", "Tamam. İşlem bitti."),
            ("B", "Have a good day.", "İyi günler dileriz."),
        ]),
        make_lines(4, [
            ("A", "This food is cold.", "Bu yemek soğuk."),
            ("B", "Excuse me. We'll bring it right away.", "Affedersiniz. Hemen getiririz."),
            ("A", "I'd like a fresh one.", "Taze bir tane istiyorum."),
            ("B", "I'll tell the kitchen.", "Mutfakta söylüyorum."),
            ("A", "How long will it take?", "Kaç dakika sürecek?"),
            ("B", "Five minutes.", "Beş dakika."),
            ("A", "Okay. I'll wait.", "Tamam. Beklerim."),
            ("B", "You're welcome. Enjoy your meal.", "Rica ederim. Afiyet olsun."),
        ]),
    ],
    "otel": [
        make_lines(1, [
            ("A", "Hello. I'd like to book a room.", "Merhaba. Bir oda ayırmak istiyorum."),
            ("B", "How many nights will you stay?", "Kaç gece kalacaksınız?"),
            ("A", "Two nights.", "İki gece."),
            ("B", "Single or double room?", "Tek mi çift mi oda?"),
            ("A", "Single room.", "Tek kişilik oda."),
            ("B", "One night is 300 lira.", "Bir gece 300 lira."),
            ("A", "I accept.", "Kabul ediyorum."),
            ("B", "Welcome. Your key is here.", "Hoş geldiniz. Anahtarınız burada."),
        ]),
        make_lines(2, [
            ("A", "I'd like to call room service.", "Oda servisi aramak istiyorum."),
            ("B", "What would you like?", "Ne istersiniz?"),
            ("A", "I'd like breakfast.", "Kahvaltı istiyorum."),
            ("B", "At what time?", "Hangi saatte?"),
            ("A", "At eight o'clock.", "Sekiz'te."),
            ("B", "Sure. Noted.", "Tabii. Not aldım."),
            ("A", "Thank you.", "Teşekkür ederim."),
            ("B", "You're welcome. Have a good day.", "Rica ederim. İyi günler."),
        ]),
        make_lines(3, [
            ("A", "I'd like to check out.", "Çıkış yapmak istiyorum."),
            ("B", "What is your room number?", "Oda numaranız nedir?"),
            ("A", "Room 305.", "Oda 305."),
            ("B", "Your bill is being prepared.", "Hesabınız hazırlanıyor."),
            ("A", "How much in total?", "Toplam ne kadar?"),
            ("B", "One hundred fifty lira.", "Yüz elli lira."),
            ("A", "Here. Credit card.", "Buyurun. Kredi kartı."),
            ("B", "Have a good day. We hope to see you again.", "İyi günler. Tekrar bekleriz."),
        ]),
        make_lines(4, [
            ("A", "There's a problem with my room.", "Odamda bir sorun var."),
            ("B", "What kind of problem?", "Ne tür bir sorun?"),
            ("A", "The air conditioning isn't working.", "Klima çalışmıyor."),
            ("B", "I'll call the technical team.", "Teknik ekibi arıyorum."),
            ("A", "How long will it take?", "Ne kadar sürecek?"),
            ("B", "Twenty minutes.", "Yirmi dakika."),
            ("A", "Okay. I'll wait.", "Tamam. Beklerim."),
            ("B", "You're welcome. Sorry.", "Rica ederim. Özür dilerim."),
        ]),
    ],
}

inserted = 0
for slug, dialogues in A1.items():
    scenario_id = scenario_ids[slug]
    for dialogue_group in dialogues:
        for dialogue_no, speaker, cefr, en, tr, line_order in dialogue_group:
            cur.execute(
                "INSERT INTO dialogue_lines (scenario_id, dialogue_no, speaker, cefr, en, tr, line_order) VALUES (?, ?, ?, 'a1', ?, ?, ?)",
                (scenario_id, dialogue_no, speaker, en, tr, line_order),
            )
            inserted += 1

conn.commit()

print()
print("=== A1 Senaryo bazli durum ===")
total = 0
for slug, scenario_id in scenario_ids.items():
    count = cur.execute("SELECT COUNT(*) FROM dialogue_lines WHERE scenario_id = ? AND cefr = 'a1'", (scenario_id,)).fetchone()[0]
    groups = cur.execute("SELECT COUNT(DISTINCT dialogue_no) FROM dialogue_lines WHERE scenario_id = ? AND cefr = 'a1'", (scenario_id,)).fetchone()[0]
    total += count
    print(f"  {slug} (id={scenario_id}): {count} A1 cumle, {groups} diyalog grubu")

print(f"\nToplam A1 cumle: {total} (8 senaryo x 4 diyalog x 8 cumle = 256)")
print(f"Eklenen satir: {inserted}")

conn.close()