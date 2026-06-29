#!/usr/bin/env python3
"""Generate words.json for QUAcademic — 100 days × 30 words (3000 total)."""
import json
import random
from pathlib import Path

random.seed(42)

def W(e, pos, ru, ex, ph, it=False):
    return {"english": e, "partOfSpeech": pos, "translation": ru, "example": ex, "phonetic": ph, "isIT": it}

# fmt: off
NOUNS = [
W("achievement","noun","достижение","Her latest achievement impressed the entire team.","/əˈtʃiːvmənt/"),
W("advantage","noun","преимущество","Having experience gives you a clear advantage.","/ədˈvæntɪdʒ/"),
W("ambition","noun","амбиция","His ambition drives him to work harder every day.","/æmˈbɪʃən/"),
W("analysis","noun","анализ","The analysis revealed several important trends.","/əˈnæləsɪs/"),
W("anxiety","noun","тревога","Public speaking often causes mild anxiety.","/æŋˈzaɪəti/"),
W("approach","noun","подход","We need a fresh approach to this problem.","/əˈproʊtʃ/"),
W("assumption","noun","предположение","That assumption turned out to be wrong.","/əˈsʌmpʃən/"),
W("atmosphere","noun","атмосфера","The restaurant has a warm, friendly atmosphere.","/ˈætməsfɪr/"),
W("attitude","noun","отношение","A positive attitude makes a big difference.","/ˈætɪtuːd/"),
W("audience","noun","аудитория","The audience applauded after the performance.","/ˈɔːdiəns/"),
W("balance","noun","баланс","Finding work-life balance takes effort.","/ˈbæləns/"),
W("barrier","noun","барьер","Language can be a barrier at first.","/ˈbæriər/"),
W("behavior","noun","поведение","His behavior at the meeting was professional.","/bɪˈheɪvjər/"),
W("benefit","noun","польза","Regular exercise has many health benefits.","/ˈbenɪfɪt/"),
W("boundary","noun","граница","Set clear boundaries with your coworkers.","/ˈbaʊndri/"),
W("budget","noun","бюджет","We stayed within our monthly budget.","/ˈbʌdʒɪt/"),
W("burden","noun","бремя","Don't carry the burden alone.","/ˈbɜːrdən/"),
W("campaign","noun","кампания","The ad campaign reached millions of viewers.","/kæmˈpeɪn/"),
W("capacity","noun","вместимость","The hall has a capacity of five hundred people.","/kəˈpæsəti/"),
W("category","noun","категория","Sort the items into the correct category.","/ˈkætəɡɔːri/"),
W("challenge","noun","вызов","Learning a language is a fun challenge.","/ˈtʃælɪndʒ/"),
W("character","noun","характер","She has a strong and honest character.","/ˈkærəktər/"),
W("circumstance","noun","обстоятельство","Under the circumstances, we made the right call.","/ˈsɜːrkəmstæns/"),
W("citizen","noun","гражданин","Every citizen has the right to vote.","/ˈsɪtɪzən/"),
W("climate","noun","климат","The climate here is mild in winter.","/ˈklaɪmət/"),
W("commitment","noun","обязательство","She showed real commitment to the project.","/kəˈmɪtmənt/"),
W("community","noun","сообщество","The local community organized a cleanup day.","/kəˈmjuːnəti/"),
W("comparison","noun","сравнение","The comparison shows a clear improvement.","/kəmˈpærɪsən/"),
W("competition","noun","конкуренция","Competition in this market is intense.","/ˌkɑːmpəˈtɪʃən/"),
W("complaint","noun","жалоба","We received a complaint about the noise.","/kəmˈpleɪnt/"),
W("concept","noun","концепция","The concept is simple but powerful.","/ˈkɑːnsept/"),
W("conclusion","noun","вывод","We reached a conclusion after long discussion.","/kənˈkluːʒən/"),
W("confidence","noun","уверенность","Practice builds confidence over time.","/ˈkɑːnfɪdəns/"),
W("conflict","noun","конфликт","They resolved the conflict peacefully.","/ˈkɑːnflɪkt/"),
W("consequence","noun","последствие","Every choice has a consequence.","/ˈkɑːnsɪkwens/"),
W("consideration","noun","соображение","Safety is our main consideration.","/kənˌsɪdəˈreɪʃən/"),
W("construction","noun","строительство","Construction on the bridge starts next month.","/kənˈstrʌkʃən/"),
W("contribution","noun","вклад","Her contribution was essential to our success.","/ˌkɑːntrɪˈbjuːʃən/"),
W("conversation","noun","разговор","We had a long conversation about the future.","/ˌkɑːnvərˈseɪʃən/"),
W("cooperation","noun","сотрудничество","Cooperation between teams improved results.","/koʊˌɑːpəˈreɪʃən/"),
W("courage","noun","смелость","It takes courage to speak up.","/ˈkɜːrɪdʒ/"),
W("creativity","noun","креативность","Creativity flourishes in a supportive environment.","/ˌkriːeɪˈtɪvəti/"),
W("crisis","noun","кризис","The company managed the crisis well.","/ˈkraɪsɪs/"),
W("criticism","noun","критика","Constructive criticism helps you improve.","/ˈkrɪtɪsɪzəm/"),
W("culture","noun","культура","American culture values independence.","/ˈkʌltʃər/"),
W("curiosity","noun","любопытство","Curiosity led her to explore new fields.","/ˌkjʊriˈɑːsəti/"),
W("deadline","noun","дедлайн","We must meet the Friday deadline.","/ˈdedlaɪn/"),
W("debate","noun","дебаты","The debate lasted for two hours.","/dɪˈbeɪt/"),
W("decision","noun","решение","Making a decision took longer than expected.","/dɪˈsɪʒən/"),
W("definition","noun","определение","Look up the definition in the dictionary.","/ˌdefɪˈnɪʃən/"),
W("demand","noun","спрос","Demand for electric cars keeps growing.","/dɪˈmænd/"),
W("depression","noun","депрессия","Exercise can help reduce depression symptoms.","/dɪˈpreʃən/"),
W("description","noun","описание","The description matches the product exactly.","/dɪˈskrɪpʃən/"),
W("desire","noun","желание","Her desire to learn never faded.","/dɪˈzaɪər/"),
W("destination","noun","пункт назначения","Our destination is San Francisco.","/ˌdestɪˈneɪʃən/"),
W("determination","noun","решимость","Determination helped him finish the marathon.","/dɪˌtɜːrmɪˈneɪʃən/"),
W("development","noun","развитие","Child development varies from kid to kid.","/dɪˈveləpmənt/"),
W("difference","noun","разница","There is a big difference between the two plans.","/ˈdɪfərəns/"),
W("difficulty","noun","трудность","We faced some difficulty at the start.","/ˈdɪfɪkəlti/"),
W("dimension","noun","измерение","Add another dimension to your analysis.","/dɪˈmenʃən/"),
W("disaster","noun","катастрофа","The flood was a local disaster.","/dɪˈzæstər/"),
W("discipline","noun","дисциплина","Self-discipline is key to success.","/ˈdɪsəplɪn/"),
W("discussion","noun","обсуждение","The discussion was lively and productive.","/dɪˈskʌʃən/"),
W("distinction","noun","различие","There is a clear distinction between the roles.","/dɪˈstɪŋkʃən/"),
W("distribution","noun","распределение","Fair distribution of resources matters.","/ˌdɪstrɪˈbjuːʃən/"),
W("diversity","noun","разнообразие","Diversity strengthens any organization.","/daɪˈvɜːrsəti/"),
W("economy","noun","экономика","The economy recovered faster than expected.","/ɪˈkɑːnəmi/"),
W("education","noun","образование","Education opens many doors in life.","/ˌedʒuˈkeɪʃən/"),
W("effect","noun","эффект","The medicine had a positive effect.","/ɪˈfekt/"),
W("efficiency","noun","эффективность","We improved efficiency by twenty percent.","/ɪˈfɪʃənsi/"),
W("effort","noun","усилие","Your effort did not go unnoticed.","/ˈefərt/"),
W("emotion","noun","эмоция","She hid her emotion during the speech.","/ɪˈmoʊʃən/"),
W("emphasis","noun","акцент","The emphasis is on quality, not speed.","/ˈemfəsɪs/"),
W("encounter","noun","встреча","Our encounter was brief but memorable.","/ɪnˈkaʊntər/"),
W("energy","noun","энергия","Solar energy is growing across the US.","/ˈenərdʒi/"),
W("environment","noun","окружающая среда","Protecting the environment is everyone's job.","/ɪnˈvaɪrənmənt/"),
W("equipment","noun","оборудование","The gym has modern equipment.","/ɪˈkwɪpmənt/"),
W("establishment","noun","учреждение","The establishment opened in nineteen eighty.","/ɪˈstæblɪʃmənt/"),
W("evidence","noun","доказательство","There is strong evidence to support the claim.","/ˈevɪdəns/"),
W("exception","noun","исключение","Everyone came except one exception.","/ɪkˈsepʃən/"),
W("exchange","noun","обмен","We had a cultural exchange program last year.","/ɪksˈtʃeɪndʒ/"),
W("existence","noun","существование","The existence of life on Mars is debated.","/ɪɡˈzɪstəns/"),
W("expectation","noun","ожидание","The results exceeded our expectations.","/ˌekspekˈteɪʃən/"),
W("experience","noun","опыт","Travel broadens your experience of the world.","/ɪkˈspɪriəns/"),
W("explanation","noun","объяснение","His explanation was clear and concise.","/ˌekspləˈneɪʃən/"),
W("expression","noun","выражение","Freedom of expression is a core value.","/ɪkˈspreʃən/"),
W("extension","noun","продление","She requested an extension on the assignment.","/ɪkˈstenʃən/"),
W("failure","noun","неудача","Failure taught him valuable lessons.","/ˈfeɪljər/"),
W("faith","noun","вера","She has faith in her team's abilities.","/feɪθ/"),
W("feature","noun","особенность","The best feature is the long battery life.","/ˈfiːtʃər/"),
W("feedback","noun","обратная связь","Honest feedback helps you grow.","/ˈfiːdbæk/"),
W("feeling","noun","чувство","I had a strange feeling something was wrong.","/ˈfiːlɪŋ/"),
W("focus","noun","фокус","Keep your focus on the main goal.","/ˈfoʊkəs/"),
W("foundation","noun","основа","Trust is the foundation of any relationship.","/faʊnˈdeɪʃən/"),
W("freedom","noun","свобода","Freedom of choice matters to Americans.","/ˈfriːdəm/"),
W("function","noun","функция","What is the main function of this tool?","/ˈfʌŋkʃən/"),
W("generation","noun","поколение","Each generation faces unique challenges.","/ˌdʒenəˈreɪʃən/"),
W("goal","noun","цель","Set a realistic goal for this quarter.","/ɡoʊl/"),
W("growth","noun","рост","The company reported steady growth.","/ɡroʊθ/"),
W("guidance","noun","руководство","Seek guidance from someone experienced.","/ˈɡaɪdəns/"),
W("habit","noun","привычка","Reading before bed became a daily habit.","/ˈhæbɪt/"),
W("happiness","noun","счастье","Happiness often comes from simple things.","/ˈhæpinəs/"),
W("hardship","noun","лишение","They endured hardship during the recession.","/ˈhɑːrdʃɪp/"),
W("health","noun","здоровье","Good health requires sleep and nutrition.","/helθ/"),
W("heritage","noun","наследие","The town preserves its cultural heritage.","/ˈherɪtɪdʒ/"),
W("honesty","noun","честность","Honesty builds trust over time.","/ˈɑːnəsti/"),
W("horizon","noun","горизонт","New opportunities appeared on the horizon.","/həˈraɪzən/"),
W("identity","noun","личность","Language shapes part of your identity.","/aɪˈdentəti/"),
W("imagination","noun","воображение","Children have a vivid imagination.","/ɪˌmædʒɪˈneɪʃən/"),
W("impact","noun","влияние","The new law had a major impact.","/ˈɪmpækt/"),
W("impression","noun","впечатление","She made a strong impression at the interview.","/ɪmˈpreʃən/"),
W("improvement","noun","улучшение","We saw a noticeable improvement this month.","/ɪmˈpruːvmənt/"),
W("income","noun","доход","His income increased after the promotion.","/ˈɪnkʌm/"),
W("independence","noun","независимость","Financial independence takes planning.","/ˌɪndɪˈpendəns/"),
W("indication","noun","признак","Dark clouds are an indication of rain.","/ˌɪndɪˈkeɪʃən/"),
W("individual","noun","личность","Every individual deserves respect.","/ˌɪndɪˈvɪdʒuəl/"),
W("industry","noun","отрасль","The tech industry moves very fast.","/ˈɪndəstri/"),
W("influence","noun","влияние","Social media has a huge influence on teens.","/ˈɪnfluəns/"),
W("information","noun","информация","Verify information before you share it.","/ˌɪnfərˈmeɪʃən/"),
W("initiative","noun","инициатива","She took the initiative to fix the problem.","/ɪˈnɪʃətɪv/"),
W("injury","noun","травма","He recovered quickly from the injury.","/ˈɪndʒəri/"),
W("insight","noun","понимание","The book offers deep insight into human nature.","/ˈɪnsaɪt/"),
W("instance","noun","случай","For instance, you could try a different approach.","/ˈɪnstəns/"),
W("instruction","noun","инструкция","Follow the instruction manual carefully.","/ɪnˈstrʌkʃən/"),
W("intention","noun","намерение","Her intention was to help, not to criticize.","/ɪnˈtenʃən/"),
W("interaction","noun","взаимодействие","Daily interaction with colleagues builds rapport.","/ˌɪntərˈækʃən/"),
W("interest","noun","интерес","She developed an interest in photography.","/ˈɪntrəst/"),
W("interpretation","noun","интерпретация","His interpretation of the data was convincing.","/ɪnˌtɜːrprɪˈteɪʃən/"),
W("introduction","noun","введение","The introduction sets the tone for the book.","/ˌɪntrəˈdʌkʃən/"),
W("investment","noun","инвестиция","Education is the best investment you can make.","/ɪnˈvestmənt/"),
W("involvement","noun","участие","Her involvement made the event a success.","/ɪnˈvɑːlvmənt/"),
W("issue","noun","вопрос","Climate change is a global issue.","/ˈɪʃuː/"),
W("judgment","noun","суждение","Use good judgment when spending money.","/ˈdʒʌdʒmənt/"),
W("justice","noun","справедливость","They fought for justice and equality.","/ˈdʒʌstɪs/"),
W("knowledge","noun","знание","Knowledge grows when you share it.","/ˈnɑːlɪdʒ/"),
W("landscape","noun","пейзаж","The desert landscape was breathtaking.","/ˈlændskeɪp/"),
W("leadership","noun","лидерство","Strong leadership inspires the whole team.","/ˈliːdərʃɪp/"),
W("legacy","noun","наследие","She left a lasting legacy in the community.","/ˈleɡəsi/"),
W("leisure","noun","досуг","I enjoy reading in my leisure time.","/ˈliːʒər/"),
W("liability","noun","обязательство","The company accepted full liability.","/ˌlaɪəˈbɪləti/"),
W("liberty","noun","свобода","Liberty is a fundamental American value.","/ˈlɪbərti/"),
W("limitation","noun","ограничение","Know your limitations and work around them.","/ˌlɪmɪˈteɪʃən/"),
W("location","noun","местоположение","The location is convenient for commuters.","/loʊˈkeɪʃən/"),
W("management","noun","управление","Good management keeps projects on track.","/ˈmænɪdʒmənt/"),
W("manner","noun","манера","She spoke in a calm and polite manner.","/ˈmænər/"),
W("material","noun","материал","Choose durable material for outdoor furniture.","/məˈtɪriəl/"),
W("meaning","noun","значение","Words can change meaning over time.","/ˈmiːnɪŋ/"),
W("measure","noun","мера","We took measures to improve security.","/ˈmeʒər/"),
W("memory","noun","память","The trip created wonderful memories.","/ˈmeməri/"),
W("mention","noun","упоминание","He made no mention of the delay.","/ˈmenʃən/"),
W("message","noun","сообщение","I left a message on your voicemail.","/ˈmesɪdʒ/"),
W("method","noun","метод","This method saves time and money.","/ˈmeθəd/"),
W("mindset","noun","образ мышления","A growth mindset helps you learn faster.","/ˈmaɪndset/"),
W("minority","noun","меньшинство","Minority voices deserve to be heard.","/maɪˈnɔːrəti/"),
W("mission","noun","миссия","Our mission is to make learning accessible.","/ˈmɪʃən/"),
W("mistake","noun","ошибка","Everyone makes mistakes from time to time.","/mɪˈsteɪk/"),
W("mixture","noun","смесь","The paint is a mixture of blue and green.","/ˈmɪkstʃər/"),
W("moment","noun","момент","Wait for the right moment to speak.","/ˈmoʊmənt/"),
W("motivation","noun","мотивация","Clear goals boost your motivation.","/ˌmoʊtɪˈveɪʃən/"),
W("movement","noun","движение","The civil rights movement changed America.","/ˈmuːvmənt/"),
W("narrative","noun","повествование","The narrative follows three main characters.","/ˈnærətɪv/"),
W("necessity","noun","необходимость","Food and water are basic necessities.","/nəˈsesəti/"),
W("negotiation","noun","переговоры","Negotiation ended with a fair agreement.","/nɪˌɡoʊʃiˈeɪʃən/"),
W("network","noun","сеть","Build a professional network while in school.","/ˈnetwɜːrk/"),
W("notion","noun","понятие","The notion of fairness varies across cultures.","/ˈnoʊʃən/"),
W("objective","noun","цель","Our objective is to finish by June.","/əbˈdʒektɪv/"),
W("obligation","noun","обязанность","You have no obligation to agree.","/ˌɑːblɪˈɡeɪʃən/"),
W("observation","noun","наблюдение","Careful observation reveals hidden patterns.","/ˌɑːbzərˈveɪʃən/"),
W("occasion","noun","случай","We dress up for special occasions.","/əˈkeɪʒən/"),
W("opinion","noun","мнение","Everyone is entitled to their own opinion.","/əˈpɪnjən/"),
W("opportunity","noun","возможность","This job is a great opportunity.","/ˌɑːpərˈtuːnəti/"),
W("option","noun","вариант","You always have more than one option.","/ˈɑːpʃən/"),
W("outcome","noun","результат","The outcome exceeded all expectations.","/ˈaʊtkʌm/"),
W("outline","noun","план","Write an outline before you start the essay.","/ˈaʊtlaɪn/"),
W("ownership","noun","владение","Home ownership is a common American dream.","/ˈoʊnərʃɪp/"),
W("participation","noun","участие","Active participation improves learning.","/pɑːrˌtɪsɪˈpeɪʃən/"),
W("partnership","noun","партнёрство","The partnership benefited both companies.","/ˈpɑːrtnərʃɪp/"),
W("passion","noun","страсть","She pursued her passion for music.","/ˈpæʃən/"),
W("patience","noun","терпение","Learning a language requires patience.","/ˈpeɪʃəns/"),
W("pattern","noun","закономерность","We noticed a pattern in the sales data.","/ˈpætərn/"),
W("perception","noun","восприятие","Public perception shifted after the announcement.","/pərˈsepʃən/"),
W("performance","noun","выступление","Her performance at work has been outstanding.","/pərˈfɔːrməns/"),
W("permission","noun","разрешение","Ask for permission before you use the car.","/pərˈmɪʃən/"),
W("personality","noun","личность","His friendly personality wins people over.","/ˌpɜːrsəˈnæləti/"),
W("perspective","noun","перспектива","Travel gives you a new perspective on life.","/pərˈspektɪv/"),
W("phenomenon","noun","явление","Social media is a modern phenomenon.","/fəˈnɑːmɪnən/"),
W("philosophy","noun","философия","Her philosophy is to stay curious.","/fəˈlɑːsəfi/"),
W("policy","noun","политика","The company updated its remote work policy.","/ˈpɑːləsi/"),
W("population","noun","население","The city population grew rapidly.","/ˌpɑːpjuˈleɪʃən/"),
W("position","noun","позиция","She applied for a management position.","/pəˈzɪʃən/"),
W("possibility","noun","возможность","There is a possibility of rain tomorrow.","/ˌpɑːsəˈbɪləti/"),
W("potential","noun","потенциал","She has enormous potential as a leader.","/pəˈtenʃəl/"),
W("practice","noun","практика","Daily practice makes a real difference.","/ˈpræktɪs/"),
W("preference","noun","предпочтение","Do you have a preference for morning or evening?","/ˈprefərəns/"),
W("preparation","noun","подготовка","Good preparation reduces stress before exams.","/ˌprepəˈreɪʃən/"),
W("presence","noun","присутствие","Her presence calmed the whole room.","/ˈprezəns/"),
W("pressure","noun","давление","Don't let pressure affect your decisions.","/ˈpreʃər/"),
W("principle","noun","принцип","He refused to compromise his principles.","/ˈprɪnsəpl/"),
W("priority","noun","приоритет","Health should be your top priority.","/praɪˈɔːrəti/"),
W("procedure","noun","процедура","Follow the standard procedure for safety.","/prəˈsiːdʒər/"),
W("process","noun","процесс","Learning is a gradual process.","/ˈprɑːses/"),
W("production","noun","производство","Production increased after the upgrade.","/prəˈdʌkʃən/"),
W("profession","noun","профессия","Teaching is a rewarding profession.","/prəˈfeʃən/"),
W("progress","noun","прогресс","You are making excellent progress.","/ˈprɑːɡres/"),
W("promise","noun","обещание","He kept his promise to call back.","/ˈprɑːmɪs/"),
W("promotion","noun","повышение","She earned a promotion after two years.","/prəˈmoʊʃən/"),
W("proportion","noun","пропорция","A large proportion of users are mobile.","/prəˈpɔːrʃən/"),
W("proposal","noun","предложение","The committee reviewed our proposal.","/prəˈpoʊzəl/"),
W("prospect","noun","перспектива","The job prospect looks promising.","/ˈprɑːspekt/"),
W("protection","noun","защита","Wear sunscreen for skin protection.","/prəˈtekʃən/"),
W("purpose","noun","цель","Find your purpose and pursue it daily.","/ˈpɜːrpəs/"),
W("quality","noun","качество","We never compromise on quality.","/ˈkwɑːləti/"),
W("quantity","noun","количество","Reduce the quantity of sugar in your diet.","/ˈkwɑːntəti/"),
W("question","noun","вопрос","Feel free to ask any question.","/ˈkwestʃən/"),
W("reaction","noun","реакция","Her reaction surprised everyone in the room.","/riˈækʃən/"),
W("reality","noun","реальность","Face reality and adapt your plans.","/riˈæləti/"),
W("reason","noun","причина","There is a good reason for the delay.","/ˈriːzən/"),
W("recognition","noun","признание","She received recognition for her research.","/ˌrekəɡˈnɪʃən/"),
W("recommendation","noun","рекомендация","I followed his recommendation and it worked.","/ˌrekəmenˈdeɪʃən/"),
W("reflection","noun","размышление","Take time for quiet reflection each evening.","/rɪˈflekʃən/"),
W("region","noun","регион","The Pacific Northwest is a rainy region.","/ˈriːdʒən/"),
W("regulation","noun","регулирование","New regulations affect small businesses.","/ˌreɡjuˈleɪʃən/"),
W("relationship","noun","отношения","Trust is essential in any relationship.","/rɪˈleɪʃənʃɪp/"),
W("relevance","noun","актуальность","The topic has great relevance today.","/ˈreləvəns/"),
W("relief","noun","облегчение","It was a relief to hear the good news.","/rɪˈliːf/"),
W("reputation","noun","репутация","The restaurant has an excellent reputation.","/ˌrepjuˈteɪʃən/"),
W("requirement","noun","требование","Meeting the requirement took extra effort.","/rɪˈkwaɪərmənt/"),
W("research","noun","исследование","More research is needed on this topic.","/rɪˈsɜːrtʃ/"),
W("resource","noun","ресурс","Use online resources to practice English.","/ˈriːsɔːrs/"),
W("response","noun","ответ","We got a quick response from support.","/rɪˈspɑːns/"),
W("responsibility","noun","ответственность","Take responsibility for your own choices.","/rɪˌspɑːnsəˈbɪləti/"),
W("result","noun","результат","Hard work leads to better results.","/rɪˈzʌlt/"),
W("revenue","noun","доход","Company revenue grew by fifteen percent.","/ˈrevənuː/"),
W("review","noun","обзор","Write a review after you finish the book.","/rɪˈvjuː/"),
W("revolution","noun","революция","The digital revolution changed how we work.","/ˌrevəˈluːʃən/"),
W("risk","noun","риск","Every investment carries some risk.","/rɪsk/"),
W("routine","noun","рутина","A morning routine sets up your whole day.","/ruːˈtiːn/"),
W("sacrifice","noun","жертва","Success often requires sacrifice.","/ˈsækrɪfaɪs/"),
W("satisfaction","noun","удовлетворение","Job satisfaction matters more than salary.","/ˌsætɪsˈfækʃən/"),
W("scenario","noun","сценарий","Plan for the worst-case scenario.","/sɪˈnærioʊ/"),
W("schedule","noun","расписание","Check the schedule for tomorrow's meetings.","/ˈskedʒuːl/"),
W("scheme","noun","схема","The color scheme looks modern and clean.","/skiːm/"),
W("section","noun","раздел","Read the first section of the chapter.","/ˈsekʃən/"),
W("security","noun","безопасность","Data security is a top concern.","/sɪˈkjʊrəti/"),
W("selection","noun","выбор","The store has a wide selection of books.","/sɪˈlekʃən/"),
W("sense","noun","смысл","That joke makes no sense to me.","/sens/"),
W("sequence","noun","последовательность","Follow the sequence shown in the diagram.","/ˈsiːkwəns/"),
W("session","noun","сессия","The training session starts at nine AM.","/ˈseʃən/"),
W("situation","noun","ситуация","Assess the situation before you act.","/ˌsɪtʃuˈeɪʃən/"),
W("skill","noun","навык","Communication is an essential skill.","/skɪl/"),
W("solution","noun","решение","We found a simple solution to the bug.","/səˈluːʃən/"),
W("source","noun","источник","Cite your source in the bibliography.","/sɔːrs/"),
W("space","noun","пространство","Make space for creativity in your schedule.","/speɪs/"),
W("species","noun","вид","Many species face extinction today.","/ˈspiːʃiːz/"),
W("speech","noun","речь","She gave an inspiring speech at graduation.","/spiːtʃ/"),
W("spirit","noun","дух","Team spirit helped us win the game.","/ˈspɪrɪt/"),
W("standard","noun","стандарт","We hold ourselves to a high standard.","/ˈstændərd/"),
W("statement","noun","заявление","The CEO issued a public statement.","/ˈsteɪtmənt/"),
W("status","noun","статус","Check the status of your application online.","/ˈsteɪtəs/"),
W("strategy","noun","стратегия","We need a new marketing strategy.","/ˈstrætədʒi/"),
W("strength","noun","сила","Know your strengths and use them wisely.","/streŋθ/"),
W("structure","noun","структура","The essay lacks a clear structure.","/ˈstrʌktʃər/"),
W("struggle","noun","борьба","The struggle for equality continues.","/ˈstrʌɡəl/"),
W("subject","noun","тема","Math was always my favorite subject.","/ˈsʌbdʒɪkt/"),
W("success","noun","успех","Success comes from consistent effort.","/səkˈses/"),
W("suggestion","noun","предложение","Thanks for your helpful suggestion.","/səˈdʒestʃən/"),
W("summary","noun","краткое изложение","Read the summary before the full report.","/ˈsʌməri/"),
W("supply","noun","запас","The supply of fresh water is limited.","/səˈplaɪ/"),
W("support","noun","поддержка","Family support means everything during hard times.","/səˈpɔːrt/"),
W("surface","noun","поверхность","Wipe the surface clean before cooking.","/ˈsɜːrfɪs/"),
W("surprise","noun","сюрприз","The party was a complete surprise.","/sərˈpraɪz/"),
W("survey","noun","опрос","We conducted a survey of five hundred users.","/ˈsɜːrveɪ/"),
W("symbol","noun","символ","The eagle is a symbol of freedom.","/ˈsɪmbəl/"),
W("symptom","noun","симптом","Fever is a common symptom of the flu.","/ˈsɪmptəm/"),
W("talent","noun","талант","She has a natural talent for languages.","/ˈtælənt/"),
W("task","noun","задача","Break a big task into smaller steps.","/tæsk/"),
W("technique","noun","техника","This technique improves your pronunciation.","/tekˈniːk/"),
W("technology","noun","технология","Technology changes faster every year.","/tekˈnɑːlədʒi/"),
W("tendency","noun","тенденция","There is a tendency to rush decisions.","/ˈtendənsi/"),
W("theory","noun","теория","The theory explains the observed behavior.","/ˈθɪri/"),
W("thought","noun","мысль","Share your thoughts in the discussion.","/θɔːt/"),
W("threat","noun","угроза","Cyber threats are growing worldwide.","/θret/"),
W("tradition","noun","традиция","Thanksgiving is an American tradition.","/trəˈdɪʃən/"),
W("training","noun","обучение","Employee training starts next Monday.","/ˈtreɪnɪŋ/"),
W("transition","noun","переход","The transition to remote work was smooth.","/trænˈzɪʃən/"),
W("trend","noun","тренд","Sustainability is a major consumer trend.","/trend/"),
W("trial","noun","испытание","The new feature is in a trial period.","/ˈtraɪəl/"),
W("trouble","noun","проблема","Don't hesitate to ask if you're in trouble.","/ˈtrʌbəl/"),
W("truth","noun","правда","Tell the truth even when it's hard.","/truːθ/"),
W("understanding","noun","понимание","Mutual understanding prevents conflicts.","/ˌʌndərˈstændɪŋ/"),
W("union","noun","союз","Workers formed a union for better pay.","/ˈjuːnjən/"),
W("unit","noun","единица","Each unit covers one grammar topic.","/ˈjuːnɪt/"),
W("value","noun","ценность","Honesty is a core value in our team.","/ˈvæljuː/"),
W("variety","noun","разнообразие","Eat a variety of fruits and vegetables.","/vəˈraɪəti/"),
W("version","noun","версия","Download the latest version of the app.","/ˈvɜːrʒən/"),
W("victory","noun","победа","The team celebrated their hard-earned victory.","/ˈvɪktəri/"),
W("view","noun","взгляд","The view from the hill was spectacular.","/vjuː/"),
W("vision","noun","видение","She shared her vision for the company.","/ˈvɪʒən/"),
W("volume","noun","объём","Turn down the volume on your headphones.","/ˈvɑːljuːm/"),
W("welfare","noun","благосостояние","Programs support the welfare of families.","/ˈwelfer/"),
W("wisdom","noun","мудрость","Age often brings wisdom and perspective.","/ˈwɪzdəm/"),
W("witness","noun","свидетель","A witness described what happened.","/ˈwɪtnəs/"),
W("workforce","noun","рабочая сила","The workforce is becoming more diverse.","/ˈwɜːrkfɔːrs/"),
W("workplace","noun","рабочее место","A respectful workplace boosts productivity.","/ˈwɜːrkpleɪs/"),
]

# IT nouns
NOUNS_IT = [
W("algorithm","noun","алгоритм","The algorithm sorts data in linear time.","/ˈælɡərɪðəm/",True),
W("api","noun","API","The mobile app connects through a REST API.","/ˌeɪ piː ˈaɪ/",True),
W("backend","noun","бэкенд","The backend handles all database queries.","/ˈbækend/",True),
W("bandwidth","noun","пропускная способность","Streaming video requires high bandwidth.","/ˈbændwɪdθ/",True),
W("browser","noun","браузер","Open the site in any modern browser.","/ˈbraʊzər/",True),
W("cache","noun","кэш","Clear the cache if the page looks outdated.","/kæʃ/",True),
W("cloud","noun","облако","We moved our servers to the cloud.","/klaʊd/",True),
W("compiler","noun","компилятор","The compiler flagged a syntax error.","/kəmˈpaɪlər/",True),
W("cybersecurity","noun","кибербезопасность","Cybersecurity training is mandatory here.","/ˈsaɪbərsɪˌkjʊrəti/",True),
W("database","noun","база данных","Store user profiles in a secure database.","/ˈdeɪtəbeɪs/",True),
W("dataset","noun","набор данных","The dataset contains ten thousand records.","/ˈdeɪtəset/",True),
W("debugging","noun","отладка","Debugging took longer than writing the code.","/diːˈbʌɡɪŋ/",True),
W("deploy","noun","развёртывание","The deploy finished without any errors.","/dɪˈplɔɪ/",True),
W("encryption","noun","шифрование","Encryption protects data in transit.","/ɪnˈkrɪpʃən/",True),
W("firewall","noun","файрвол","Configure the firewall to block unknown ports.","/ˈfaɪərwɔːl/",True),
W("frontend","noun","фронтенд","The frontend team redesigned the homepage.","/ˈfrʌntend/",True),
W("framework","noun","фреймворк","We built the app using a popular framework.","/ˈfreɪmwɜːrk/",True),
W("github","noun","GitHub","Push your changes to GitHub before Friday.","/ˈɡɪthʌb/",True),
W("hardware","noun","аппаратное обеспечение","Upgrade the hardware to run AI models faster.","/ˈhɑːrdwer/",True),
W("infrastructure","noun","инфраструктура","Cloud infrastructure scales with demand.","/ˈɪnfrəstrʌktʃər/",True),
W("interface","noun","интерфейс","The user interface feels intuitive and clean.","/ˈɪntərfeɪs/",True),
W("kubernetes","noun","Kubernetes","We orchestrate containers with Kubernetes.","/ˌkuːbərˈnetiːz/",True),
W("latency","noun","задержка","High latency makes video calls frustrating.","/ˈleɪtənsi/",True),
W("machine","noun","машина","The machine learning model improved accuracy.","/məˈʃiːn/",True),
W("malware","noun","вредоносное ПО","Never open attachments that may contain malware.","/ˈmælwer/",True),
W("microservice","noun","микросервис","Each microservice handles one business function.","/ˈmaɪkroʊˌsɜːrvɪs/",True),
W("middleware","noun","промежуточное ПО","Middleware connects the app to legacy systems.","/ˈmɪdlwer/",True),
W("model","noun","модель","The AI model was trained on a large dataset.","/ˈmɑːdəl/",True),
W("module","noun","модуль","Import the module at the top of your script.","/ˈmɑːdjuːl/",True),
W("monitoring","noun","мониторинг","Set up monitoring for server uptime.","/ˈmɑːnɪtərɪŋ/",True),
W("pipeline","noun","конвейер","The CI pipeline runs tests on every commit.","/ˈpaɪplaɪn/",True),
W("plugin","noun","плагин","Install a plugin to add dark mode support.","/ˈplʌɡɪn/",True),
W("prompt","noun","промпт","Write a clear prompt to get better AI output.","/prɑːmpt/",True),
W("protocol","noun","протокол","HTTP is the standard web protocol.","/ˈproʊtəkɔːl/",True),
W("proxy","noun","прокси","Route traffic through a proxy for testing.","/ˈprɑːksi/",True),
W("query","noun","запрос","Optimize the database query for speed.","/ˈkwɪri/",True),
W("repository","noun","репозиторий","Clone the repository to your local machine.","/rɪˈpɑːzɪtɔːri/",True),
W("runtime","noun","среда выполнения","The runtime threw an unexpected exception.","/ˈrʌntaɪm/",True),
W("sandbox","noun","песочница","Test new code in a sandbox environment.","/ˈsændbɑːks/",True),
W("server","noun","сервер","The server restarted during the night.","/ˈsɜːrvər/",True),
W("snippet","noun","фрагмент кода","Copy this code snippet into your project.","/ˈsnɪpɪt/",True),
W("software","noun","программное обеспечение","Open-source software powers much of the web.","/ˈsɔːftwer/",True),
W("stack","noun","стек","Our tech stack includes Python and React.","/stæk/",True),
W("subnet","noun","подсеть","Assign the server to a private subnet.","/ˈsʌbnet/",True),
W("syntax","noun","синтаксис","Fix the syntax error on line forty-two.","/ˈsɪntæks/",True),
W("template","noun","шаблон","Use this template to scaffold a new project.","/ˈtemplət/",True),
W("terminal","noun","терминал","Run the command in your terminal window.","/ˈtɜːrmɪnəl/",True),
W("token","noun","токен","The API token expires after twenty-four hours.","/ˈtoʊkən/",True),
W("toolchain","noun","набор инструментов","Update the toolchain before the next release.","/ˈtuːltʃeɪn/",True),
W("uptime","noun","время работы","Our service guarantees ninety-nine percent uptime.","/ˈʌptaɪm/",True),
W("variable","noun","переменная","Declare the variable before you use it.","/ˈveriəbl/",True),
W("versioning","noun","версионирование","Semantic versioning helps track breaking changes.","/ˈvɜːrʒənɪŋ/",True),
W("virtualization","noun","виртуализация","Virtualization reduces hardware costs.","/ˌvɜːrtʃuələˈzeɪʃən/",True),
W("webhook","noun","вебхук","Configure a webhook to receive event notifications.","/ˈwebhʊk/",True),
W("workflow","noun","рабочий процесс","Automate the workflow to save hours each week.","/ˈwɜːrkfloʊ/",True),
W("workspace","noun","рабочая область","Open the project in your IDE workspace.","/ˈwɜːrkspeɪs/",True),
]
# fmt: on

def load_more_words():
    """Load additional words from companion data file if present."""
    data_path = Path(__file__).parent / "word_pools_extra.py"
    if data_path.exists():
        ns = {}
        exec(data_path.read_text(encoding="utf-8"), ns)
        return ns.get("NOUNS_EXTRA", []), ns.get("ADJ_EXTRA", []), ns.get("VERB_EXTRA", []), ns.get("NOUNS_IT_EXTRA", []), ns.get("ADJ_IT_EXTRA", []), ns.get("VERB_IT_EXTRA", [])
    return [], [], [], [], [], []

def assign_days(nouns, adjs, verbs, days=100):
    assert len(nouns) >= days * 10, f"Need {days*10} nouns, have {len(nouns)}"
    assert len(adjs) >= days * 10, f"Need {days*10} adjs, have {len(adjs)}"
    assert len(verbs) >= days * 10, f"Need {days*10} verbs, have {len(verbs)}"
    words = []
    wid = 1
    for day in range(1, days + 1):
        for bucket, pos_list in [(nouns, "noun"), (adjs, "adjective"), (verbs, "verb")]:
            start = (day - 1) * 10
            chunk = bucket[start:start + 10]
            for w in chunk:
                entry = dict(w)
                entry["id"] = wid
                entry["dayIndex"] = day
                if entry.get("partOfSpeech") != pos_list:
                    entry["partOfSpeech"] = pos_list
                words.append(entry)
                wid += 1
    return words

def main():
    from word_pools_extra import ADJECTIVES, ADJECTIVES_IT, VERBS, VERBS_IT, NOUNS_EXTRA
    nouns = NOUNS + NOUNS_IT + NOUNS_EXTRA
    adjs = ADJECTIVES + ADJECTIVES_IT
    verbs = VERBS + VERBS_IT
    # dedupe by english
    def dedupe(lst):
        seen = set()
        out = []
        for w in lst:
            if w["english"].lower() not in seen:
                seen.add(w["english"].lower())
                out.append(w)
        return out
    nouns, adjs, verbs = dedupe(nouns), dedupe(adjs), dedupe(verbs)
    random.shuffle(nouns)
    random.shuffle(adjs)
    random.shuffle(verbs)
  # ensure IT words spread: interleave IT into each pool
    it_n = [w for w in nouns if w.get("isIT")]
    gen_n = [w for w in nouns if not w.get("isIT")]
    it_a = [w for w in adjs if w.get("isIT")]
    gen_a = [w for w in adjs if not w.get("isIT")]
    it_v = [w for w in verbs if w.get("isIT")]
    gen_v = [w for w in verbs if not w.get("isIT")]
    def mix(gen, it, total=1000):
        result = []
        gi, ii = 0, 0
        for i in range(total):
            if i % 5 == 4 and ii < len(it):
                result.append(it[ii]); ii += 1
            elif gi < len(gen):
                result.append(gen[gi]); gi += 1
            elif ii < len(it):
                result.append(it[ii]); ii += 1
        return result
    nouns = mix(gen_n, it_n, 1000)
    adjs = mix(gen_a, it_a, 1000)
    verbs = mix(gen_v, it_v, 1000)
    words = assign_days(nouns, adjs, verbs, 100)
    out = Path(__file__).parent.parent / "QUAcademic" / "Resources" / "words.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    with open(out, "w", encoding="utf-8") as f:
        json.dump(words, f, ensure_ascii=False, indent=2)
    it_count = sum(1 for w in words if w.get("isIT"))
    print(f"Generated {len(words)} words, {it_count} IT ({100*it_count/len(words):.1f}%), days={words[-1]['dayIndex']}")
    print(f"Written to {out}")

if __name__ == "__main__":
    main()
