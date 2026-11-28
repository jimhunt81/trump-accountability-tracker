import re
HEADINGS=[
 ('Corruption',['Conflict of interest','Pay-to-play','Trump crypto','Controversial pardons']),
 ('Abuse of Power',['Authoritarian overreach','Weaponizing the DOJ','Malicious prosecutions','Obstruction of Congress/Judiciary','Impoundment violations','Orwellian actions']),
 ('Immigration and ICE',['Immigration','ICE: Acts of cruelty','ICE: Unlawful detentions and deportations']),
 ('DOGE',['DOGE lies/misinformation','DOGE: Acts of cruelty','DOGE: Conflicts of interest','DOGE: Law and privacy violations']),
 ('Cruelty and Bigotry',['Dehumanization of vulnerable people','Racism: Nazi or Nazi-adjacent','Scapegoating DEI','Anti-intellectualism']),
 ('Epstein Files and Sexual Predators',['Epstein files','Relationships with sexual predators']),
 ('War, National Security, and Foreign Policy',['Warmongering','Gaza','Trump as a national security threat']),
 ('Truth and Fitness',['Blatant lies','Cognitive and health decline','Unhinged and odd social media posts','Wtf is he talking about?','Embarrassing us']),
 ('Government Dysfunction',['Administration drama and dysfunction','Resignations in protest','Economy','Health and science']),
]
TAG2H={t:h for h,ts in HEADINGS for t in ts}
# (tag, weight, regex)
R=[
# Epstein
('Epstein files',6,r'epstein|maxwell|\bETA\b|transparency act|epstein survivors|the files'),
('Relationships with sexual predators',7,r'sexual(ly)? (assault|abuse|predator|misconduct)|predator|pedophil|pedo\b|\brap(e|ed|ist)\b|grop|trafficking|andrew tate|matt gaetz|prince andrew|sex offender|molest|underage|minors?\b'),
# ICE / immigration
('ICE: Unlawful detentions and deportations',5,r'\bdetain|detention|deport|\bdeported|el salvador|cecot|alligator alcatraz|abrego|habeas|due process|u\.?s\.? citizens? (was|were|has been|have been|being)? ?(detained|arrested)|green card|without (a )?warrant|wrongfully|removals?\b|ice detain|deportation flights?'),
('ICE: Acts of cruelty',5,r'\bICE\b.*(beat|shot|shoot|kill|murder|died|death|tear gas|pepper|zip|drag|tackl|child|kids|pregnan|toddler|elderly|veteran|mask|abuse|assault|violent|chok)|(beat|shot|shoot|kill|murder|died|death|tear gas|pepper|tackl|drag|abuse|assault).*\bICE\b|border patrol.*(shot|kill|tear gas|pepper)|bovino'),
('Immigration',4,r'immigra|\bICE\b|migrant|refugee|asylum|border|visa|birthright|\btps\b|temporary protected|daca|dreamers|noem|homan|undocumented|\bdhs\b|citizenship|naturaliz|h-1b|travel ban|sanctuary'),
# DOGE
('DOGE: Conflicts of interest',6,r'(doge|musk|elon).*(contract|starlink|spacex|tesla|xai|grok|conflict|stock|profit|neuralink)|(contract|starlink|spacex|tesla|conflict).*(doge|musk|elon)'),
('DOGE: Law and privacy violations',6,r'(doge|musk).*(data|privacy|social security numbers|irs|treasury|payment system|access|unlawful|illegal|lawsuit|court|judge|security clearance|classified|whistleblower|breach)|(data|privacy|payment system).*(doge)'),
('DOGE: Acts of cruelty',5,r'(doge|musk).*(fire|fired|layoff|laid off|cut|gut|usaid|veterans|probationary|dismantl|shut)|usaid|probationary employees|fork in the road|mass layoff|\brif\b|reductions? in force'),
('DOGE lies/misinformation',5,r'(doge|musk).*(lie|lied|claim|false|wrong|savings|receipts|misinform|fake|debunk)|doge (savings|receipts)|wall of receipts'),
('DOGE: Acts of cruelty',3,r'\bdoge\b|elon musk|\bmusk\b'),
('ICE: Unlawful detentions and deportations',7,r'deport(s|ed|ing|ation)?\b|alligator alcatraz|cecot'),
('Pay-to-play',9,r'qatar.{0,40}(jet|plane|747)|(jet|plane|747).{0,40}qatar|emolument'),
# Corruption
('Trump crypto',7,r'crypto|bitcoin|meme ?coin|\$trump|world liberty|stablecoin|usd1|coin\b|tokens?\b|binance|\bwlfi\b|dogecoin|defi|kalshi|polymarket|prediction market'),
('Controversial pardons',7,r'pardon|commut|clemency'),
('Pay-to-play',6,r'pay[- ]to[- ]play|donat|donor|megadonor|\bpac\b|super pac|ballroom|inauguration fund|dinner|qatar.*(jet|plane)|(jet|plane).*qatar|\bgift|\$1 million|\$\d+ ?(million|m|k) to|bribe|lobby|access to trump|paid .* to (meet|dine)|settlement.*library|library.*settlement|\btip\b'),
('Conflict of interest',6,r'conflict of interest|enrich|profit|golf course|golf club|golf resort|golfing on taxpayer|trump tower|trump org|trump media|truth social stock|\bdjt\b|trump jr|eric trump|don jr|kushner|jared|ivanka|witkoff|lutnick|stocks?\b|insider trading|bonds?\b|shares\b|business(es)?\b|hotels?\b|resorts?\b|trump family|\bbillion\b.*(trump|family)|emoluments|personal (gain|lawyer)|merch|own(s|ed) by|real estate|branded'),
# Abuse of Power
('Weaponizing the DOJ',6,r'\bdoj\b|justice department|department of justice|attorney general|\bbondi\b|blanche|kash patel|\bfbi\b|\bpatel\b|bove|halligan|pirro|ed martin|weaponiz|investigat(e|ion|ing) (his|political|democrat|critics|rivals|opponents)|\bfire[sd]? .*prosecutor|enemies list'),
('Malicious prosecutions',7,r'indict|prosecut|comey|letitia james|\bjames\b.*(indict|charge)|john bolton|schiff|lisa cook|charged|grand jury|criminal referral|lawsuit against|sues|sued|arrest(ed|s)? (a |an )?(judge|mayor|congress|journalist|democrat|governor|senator|protester)|subpoena'),
('Obstruction of Congress/Judiciary',6,r'supreme court|judge|court order|ruling|contempt|defy|defies|defied|ignor(e|es|ed|ing) (the )?(court|judge|order|congress)|congress\b|congressional|subpoena|inspector general|\bgao\b|oversight|judiciary|injunction|unconstitutional|filibuster|senate\b|speaker johnson|mike johnson|shutdown|shut down the government|government shutdown'),
('Impoundment violations',8,r'impound|withh[eo]ld(ing)? (funds|funding|money|grants|aid)|freez(e|es|ing) (federal )?(funds|funding|grants|aid)|frozen funds|pocket rescission|rescission|funding freeze|congressionally (approved|appropriated)|appropriat|claw ?back|holding up .*(funding|grants)|cut(s|ting)? funding|defund|halts? (funding|grants)'),
('Orwellian actions',6,r'orwell|rename|renamed|renaming|gulf of america|department of war|scrub|erase|erasing|remov(e|ed|ing) (from )?(website|history|exhibit|book|museum|webpage|mention)|smithsonian|ban(s|ned)? (books|words)|banned words|propaganda|loyalty|surveil|palantir|facial recognition|database|registry|watchlist|censor|press (pool|access)|associated press|\bap\b.*ban|fcc|brendan carr|broadcast licen|kimmel|first amendment|free speech|journalist|reporters?\b|media\b|newspaper|cbs\b|abc\b|pbs\b|npr\b|voice of america|kennedy center|monument|statue|portrait|painting|rewrit(e|ing) history'),
('Authoritarian overreach',5,r'executive order|national guard|insurrection act|martial law|troops|military (in|on|to) (american|u\.s\.|our) (cities|streets)|deploy.*(city|cities|chicago|portland|los angeles|minneapolis|d\.?c\.?|memphis|new york)|third term|2028|dictator|authoritarian|no kings|\bking\b|fascis|emergency powers|national emergency|tariff.*emergency|federaliz|cancel elections|rig (the )?elections?|ballots?\b|voting|voters?\b|mail-in|save act|gerrymander|redistrict|midterm|crackdown|protest(ers)?|unconstitutional|purge|retaliat|revok|security clearance|law firm|loyalty|obey|absolute power|power he|hatch act|unitary|immunity'),
# Cruelty
('Scapegoating DEI',7,r'\bdei\b|diversity|equity|inclusion|affirmative action|woke|\bdeia\b|gender ideology|trans\b|transgender|lgbt|pride\b|gay\b|drag queens?|drag shows?'),
('Racism: Nazi or Nazi-adjacent',7,r'nazi|hitler|white suprem|white nationalist|neo-?nazi|fascist salute|\bsalute\b|racis|racial|afrikaner|white south african|black (history|majority|americans|people|soldiers|veterans)|confederate|segregat|kkk|klan|antisemit|jim crow|slur|n-word|replacement theory|great replacement|civil rights|voting rights act|juneteenth|\bmlk\b|martin luther king'),
('Dehumanization of vulnerable people',5,r'disab|homeless|poor\b|snap\b|food stamp|medicaid|wic\b|veterans? (benefit|cut|affairs)|\bva\b|seniors|elderly|children|kids|autism|vulnerable|insects|vermin|animals|garbage|shithole|trannies|refugees|head start|meals|hungry|starv|aids\b|hiv\b|\bdisabled\b|institutionaliz'),
('Anti-intellectualism',6,r'universit|college|harvard|columbia|education|department of education|school|student|scien(ce|tist)|research|grants?\b|\bnih\b|\bnsf\b|academi|professor|teacher|books?\b|librar|museum|smithsonian|climate|vaccines? cause|autism|tylenol|arts\b|humanities|historian|statistics|bls|bureau of labor'),
# War
('Gaza',8,r'gaza|netanyahu|israel|palestin|hamas|west bank|riviera|board of peace'),
('Warmongering',6,r'\bwar\b|wars|invad|invasion|(?<!hunger )strikes?\b|bomb|military|missile|troops|iran|venezuela|maduro|greenland|panama canal|canada.*(51st|state)|51st state|cuba|annex|hormuz|boat strike|drug boats|airstrike|nuclear|pentagon|hegseth|department of war|navy|army|marines|servicemembers?|soldiers|war crimes?|fire on|exchange fire|caribbean'),
('Trump as a national security threat',7,r'national security|signal ?(chat|gate)|classified|putin|russia|kremlin|ukraine|zelensky|nato|china|xi jinping|north korea|kim jong|intelligence|cia\b|\bnsa\b|cyber|leak(s|ed)?\b|spy|espionage|adversar|allies|tulsi|gabbard|security clearance|saudi|\bmbs\b|qatar|g7|g20|diplomat|ambassador|tulsi'),
('Trump as a national security threat',4,r'europe|e\.u\.\b|foreign leaders?|foreign policy|state department|rubio|g7|g20|summit|allies|india|pakistan|japan|mexico|canada|denmark|united kingdom|u\.k\.\b|france|germany|south africa|argentina|brazil|world leaders'),
('Malicious prosecutions',5,r'mamdani|denaturaliz|threaten(s|ed)? (him |her |them )?with (arrest|prosecution|jail)|arrest (him|her|them)'),
# Truth & fitness
('Blatant lies',6,r'\blie[sd]?\b|lying|liar|falsely|false(hood)?|without evidence|no evidence|debunk|fact.?check|misinformation|disinformation|claimed|falsely claim|fake\b|made up|exaggerat|baseless|conspiracy|rigged|stolen election|2020 election'),
('Cognitive and health decline',7,r'asleep|falls? asleep|dozed|sleeping\b|cognitive|dementia|confus|his health|trump.s health|president.s health|bruis|swollen|ankle|cankles|makeup|mri|physical|doctor|medical|sundown|mental (acuity|decline|fitness)|25th amendment|slur(red|ring)|stumbl|disoriented|aging|drowsy|limp(ing)?\b|hand bruis|oldest president'),
('Unhinged and odd social media posts',7,r'truth social|posted|posts|post(ed)? (an?|another)|tweet|retweet|meme|ai (image|video|slop|generated)|ai-generated|social media|tirade|rant|all caps|3 ?am|late[- ]night|reposted|x\.com|instagram|video of himself'),
('Wtf is he talking about?',6,r'rambl|bizarre|weird|strange|odd\b|oddly|nonsens|incoheren|word salad|gibberish|wtf|the weave|sharks|windmill|hannibal lecter|magnets|batter(y|ies)|what (is|was) he talking|made no sense|mispronounc|confused (\w+ )?with|said (that )?he (is|was) |claims? (to be|he)'),
('Embarrassing us',5,r'embarrass|humiliat|laugh(ed|ing|s)? at|mock(ed|s|ing)?\b|booed|snub|ridicul|international(ly)?|world leaders|allies|king charles|the pope|pope leo|vatican|fifa|world cup|olympic|nobel|protest(ers)? in|burn(ing)? american flags|tourism|tourists|boycott|insult|rude|gaffe|disrespect|parade|military parade|birthday'),
# Dysfunction
('Resignations in protest',8,r'resign|quit|quits|step(s|ped)? down|walk(s|ed)? out|pulling out|pull(s|ed)? out|leav(e|es|ing) (the|his|her) (post|job|role)|exodus|in protest'),
('Economy',6,r'tariff|econom|recession|inflation|stock market|dow\b|s&p|nasdaq|gdp|jobs report|unemployment|layoffs|prices|price of|gas prices|grocer|eggs?\b|beef|farmer|trade (war|deal)|interest rate|federal reserve|fed\b|powell|debt|deficit|tax(es)?\b|bls|consumer|market|dollar|bankrupt|housing|mortgage|wages|manufactur|imports?|exports?|supply chain|recession|big beautiful bill|bbb|subsid|aca\b|social security|medicare|snap|shutdown'),
('Health and science',6,r'rfk|kennedy jr|\bhhs\b|\bcdc\b|\bfda\b|\bnih\b|vaccin|measles|mumps|polio|covid|flu|pandemic|disease|outbreak|public health|tylenol|autism|fluoride|raw milk|science|scientist|research|climate|noaa|nasa|epa|environment|pollut|fema|hurricane|wildfire|flood|hospitals\b|health care|healthcare|medicaid|medicare|obamacare|aca\b|prescription drug|drug prices|cancer|abortion|ivf|mifepristone|food safety|cyclospora|salmonella|screwworm|bird flu|e\. coli|diarrhea|clean energy|wind (farm|power|turbine|energy)|offshore wind|solar|coal\b|drilling'),
('Administration drama and dysfunction',6,r'approval rating|polls? (show|shows|showing)|\bpoll\b|polling|gallup|flipped|flips? (a |the )?(seat|district)|special election|primary|retire|mass shooting'),
('Economy',5,r'oil\b|gas prices|diesel|budget'),
('Administration drama and dysfunction',3,r'administration|white house|cabinet|secretary|hegseth|noem|vance|leavitt|miller|vought|staff|aide|chaos|infighting|feud|fired|firing|ousted|incompeten|mistake|blunder|error|typo|confusion|chaotic|reversal|walk(s|ed)? back|backtrack|u-turn|flip-flop|drunk|alcohol|nominee|nominat|appoint|shutdown|government shut|federal workers|furlough'),
]
CR=[(t,w,re.compile(r'\b(?:'+p+r')',re.I)) for t,w,p in R]
def classify(text):
    sc={}
    for t,w,rx in CR:
        n=len(rx.findall(text))
        if n: sc[t]=max(sc.get(t,0), w+min(n-1,2))  # take max weight per tag
    return sc
