// Haberlerin İngilizcesi (kimliğe göre). Türkçeleri news.ts'te; yeni haber eklenince buraya da yaz (yoksa İngilizcede
// Türkçe görünür). Tarih ve görseller Türkçe kayıttan gelir; captions görsellerle aynı sırada. Görselde yazı varsa
// İngilizcesi cover ve files ile verilir (public/news'teki dosya adı).

import { img, type NewsSection } from './newsData';
import { SOUND_CREDITS } from '../audio/credits';

export interface NewsText {
  title: string;
  summary: string;
  cover?: string;
  files?: string[];
  captions?: string[];
  sections: NewsSection[];
}

export const NEWS_EN: Record<string, NewsText> = {
  'google-play-discord': {
    title: 'We are on Google Play, and our Discord server is open',
    summary: 'WarSimBox is now on Google Play. Our Discord server is open too: share your clips, report bugs and find your next rival. To thank the players who joined our closed test, we are giving them 1,000 Emerald Turtles.',
    sections: [
      {
        heading: 'Announcement video',
        video: { src: img('play-discord-video.mp4'), poster: img('play-discord-video.webp'), caption: 'Our Google Play and Discord announcement.' },
      },
      {
        heading: 'Google Play',
        bullets: [
          'Open Google Play on your Android phone, search for WarSimBox and install it for free.',
          'With the same account your saves, scores and looks are the same on your phone and your computer. You can start a campaign on the bus and continue it on your computer at home.',
        ],
        go: { text: 'Open in Google Play', href: 'https://play.google.com/store/apps/details?id=com.warsimbox.app' },
      },
      {
        heading: 'Thank you, test pilots',
        bullets: [
          'We could not have done this without the players who joined our closed test on Google Play.',
          'Everyone with the “Test pilot” badge gets 1,000 Emerald Turtles. They are added to your account when you enter the game.',
          'If you play in the app, you can spend your turtles in the browser: log in to warsimbox.com with the same account.',
        ],
      },
      {
        heading: 'Our Discord server',
        bullets: [
          'Share clips and screenshots on our Discord server, report bugs and send us your ideas.',
          'Open a voice room for two to five players and take on your friends in the same campaign.',
        ],
        go: { text: 'Join the Discord server', href: 'https://discord.gg/FbKjFuB5wY' },
      },
      {
        heading: 'If you play on a computer',
        bullets: [
          'Our launcher for Windows and Linux opens the game in its own window, downloads updates by itself and works without an internet connection.',
        ],
        go: { text: 'Download for your computer', href: '/indir/' },
      },
    ],
  },
  'super-sabre': {
    title: 'From Sabre to Super Sabre (early access)',
    summary: 'The F-100D Super Sabre, the first 2nd-generation jet we are ready to show, is flying on the early access server with its afterburner, supersonic speed and four guided missiles. The F-86F Sabre has been rebuilt too.',
    captions: [
      'An F-100D fires its first Sidewinder.',
      'Two Super Sabres over the base at night, afterburners lit.',
      'The rebuilt F-86F Sabre.',
    ],
    sections: [
      {
        heading: 'F-100D Super Sabre',
        bullets: [
          'The F-100D was modelled from scratch after real photos. It has four 20 mm cannons and reaches Mach 1.4.',
          'When the afterburner comes on, the nozzle opens first, then the flame lights and thrust rises by more than half. At night the flame lights up the runway.',
          'A vapour cone forms around the aircraft as it nears the speed of sound. You hear the sonic boom after it has passed you.',
          'It carries four Sidewinders. You start with the AIM-9B, and research unlocks the AIM-9E and AIM-9J.',
        ],
      },
      {
        heading: 'Rebuilt aircraft',
        bullets: [
          'Counting the Sabre, 14 aircraft have been rebuilt so far with new models and new paint. Most of them are already in the main game, so see how many you can spot.',
          'We will keep working through the rest.',
        ],
      },
      {
        heading: 'Fly it before everyone else',
        buy: true,
        bullets: [
          'The early access server is open to level 3 supporters. Level 3 costs $10 or €10, a one-time payment, not a subscription.',
          'The F-100D is not alone there: you will also be the first to see the other new jets, which we are not naming yet.',
          'If you are already a supporter, you pay only the difference.',
          'Open it with the Early access server button below “Start game” in the main menu, using the same account. Your saves there are separate from the ones in the main game.',
          'Level 3 also gives you the gold badge, 2 extra save slots and sandbox mode, and it removes the promo breaks.',
        ],
      },
      {
        heading: 'Also new in the main game',
        bullets: [
          'Every aircraft lifts off the runway more naturally.',
          'The maps now have morning mist, light shafts and birds.',
        ],
      },
      {
        heading: 'What comes next',
        bullets: [
          'The 2nd-generation update is not finished. More jets, more rebuilt aircraft and more improvements are on the way.',
          'All of it will come to the main game when it is ready, and we will let you know when it does.',
        ],
      },
    ],
  },
  'zumrut-kaplumbaga': {
    title: 'New currency: the Emerald Turtle',
    summary: 'The game has a new currency. Use Emerald Turtles to buy hangar keys or rent an extra save slot.',
    files: ['kaplumbaga-pencere-en.webp', 'kaplumbaga-anahtar-en.webp', 'kaplumbaga-kayit-en.webp'],
    captions: [
      'The turtle window opens from the button at the top of the main menu.',
      'You buy hangar keys in the daily shop.',
      'You rent an extra save slot below your list of saves.',
    ],
    sections: [
      {
        heading: 'Hangar keys',
        bullets: [
          'A hangar key costs 400 turtles. Keys buy the festive looks in the daily shop.',
          'You still earn keys from daily quests, and those need no turtles.',
        ],
      },
      {
        heading: 'Extra save slot',
        bullets: [
          'You can rent one more save slot: 600 turtles for 1 week, 1,100 for 2 weeks or 2,000 for 1 month.',
          'When it ends your save is not deleted: you can load it, just not overwrite it. You can rent again at any time.',
        ],
      },
      {
        heading: 'Good to know',
        buy: 'turtles',
        bullets: [
          'Turtles are bought with real money, give no advantage in battle and never expire.',
          'There are four packs: 800, 1,200, 1,700 and 3,000 turtles. The turtle button at the top of the main menu shows the prices.',
          'If you have not spent any turtles since your purchase, you can ask for a refund within 5 days.',
          'If you are under 18, ask a parent first.',
        ],
        links: [{ text: 'Emerald Turtle terms and refunds', href: '/en/emerald-turtle-terms/' }],
      },
    ],
  },
  'ucaksavar-araclari': {
    title: 'Anti-aircraft vehicles are here (early access)',
    summary: 'Wirbelwind, ZSU-23-4M2, M163 and more: 17 anti-aircraft vehicles and 12 new guns are on the early access server. British and Japanese vehicles are on the way.',
    files: ['arac-zsu.webp', 'arac-wirbelwind.webp', 'arac-m163.webp', 'arac-agac-en.webp'],
    captions: [
      'ZSU-23-4M2: four 23 mm barrels.',
      'Flakpanzer IV Wirbelwind: four 20 mm barrels.',
      'M163: the six-barrelled 20 mm Vulcan and its radar.',
      'Every country has its own air defence tree; this is Germany’s.',
    ],
    sections: [
      {
        heading: 'Video',
        video: { src: img('arac-video.mp4'), poster: img('arac-kapak.webp'), caption: 'In-game footage.' },
      },
      {
        heading: 'What’s new',
        bullets: [
          'The USA, Germany and the Soviet Union get 17 anti-aircraft vehicles in total.',
          'USA: M13, M16, M19A1, M42 Duster and M163.',
          'Germany: Flakpanzer I, Sd.Kfz. 6/2, Sd.Kfz. 251/21, Wirbelwind, Ostwind II and Kugelblitz.',
          'Soviet Union: GAZ-MM, BTR-152A, BTR-152D, BTR-ZD, ZSU-57-2 and ZSU-23-4M2.',
          '12 new anti-aircraft guns were added, and the 15 older ones were remodelled from scratch. Muzzle flash, smoke and tracers now depend on the weapon.',
          'Every country has its own air defence tree: pick a country and you research its guns and vehicles.',
        ],
      },
      {
        heading: 'What’s next',
        bullets: [
          'British and Japanese anti-aircraft vehicles are next, including the Crusader AA, the Skink and the Falcon.',
          'New vehicles will reach early access first too. All of them will come to the main game later, and we will let you know when they do.',
        ],
      },
      {
        heading: 'If you want to play them now',
        buy: true,
        bullets: [
          'The early access server is open to level 3 supporters. Level 3 is $10, a one-time payment, not a subscription.',
          'If you are already a supporter, you pay only the difference.',
          'Use the Early access server button below “Start game” in the main menu and the same account. Your saves there are separate from the main game.',
          'Level 3 also gives you a gold badge, +2 save slots and sandbox mode, and removes promo breaks.',
        ],
      },
      {
        heading: 'How to use them',
        bullets: [
          'Unlock a vehicle in Research → Air defence and build it in a factory. Finished vehicles go into storage.',
          'Tap your battery on the map, pick a gun pit and place the vehicle. It fires by itself at enemies in range.',
          'For now vehicles do not drive around the map; they fight from their dug-in place in the battery.',
        ],
      },
    ],
  },
  'masaustu-uygulamasi': {
    title: 'The desktop app is here: Windows and Linux',
    summary: 'You can now install WarSimBox on your computer. It has its own launcher; the game opens in its own window, updates download by themselves, and you can play without an internet connection.',
    cover: 'masaustu-kapak-en.webp',
    files: ['masaustu-indirme-en.webp', 'masaustu-ayarlar-en.webp'],
    captions: [
      'On first launch the game files download once; the speed, the amount downloaded and the time left are on screen.',
      'Settings: language, screen, graphics quality, what happens when you quit the game, and download speed.',
    ],
    sections: [
      {
        heading: 'How to get it',
        bullets: [
          'On a computer, press Download in the main menu or go to warsimbox.com/indir. The page highlights the right package for your computer.',
          'There is an installer for Windows 10 and 11, and a .deb package and an AppImage for Linux. There is no Mac version yet.',
          'The app is not signed yet, so Windows may say “Windows protected your PC” the first time you run it: click “More info”, then “Run anyway”. The download page shows the steps with pictures.',
          'On phones, you play in the browser as before.',
        ],
      },
      {
        heading: 'The launcher',
        bullets: [
          'The game files download once on first launch (about 140 MB). Later updates download only the files that changed.',
          'Updates arrive by themselves: the launcher looks for a new version when it starts, when you come back from the game and while it sits open.',
          'You can pause and resume the download and cap its speed. The speed, the amount downloaded and the time left are on screen.',
          'The news is in the launcher too. In Settings you choose the language, full screen or window, graphics quality and what happens when you quit the game.',
          '“Verify” checks the game files and downloads any broken ones again.',
        ],
      },
      {
        heading: 'Your account and saves',
        bullets: [
          'Log in with the same account in the app: your cloud saves, scores, looks and keys come with you.',
          'If you played as a guest in a browser, those saves stay in that browser.',
          'Without internet you play the last downloaded version; your saves go to the cloud once you are back online.',
        ],
      },
    ],
  },
  'kis-guncellemesi': {
    title: 'Winter is here: snow, holiday looks and playing with friends',
    summary: 'The maps are covered in snow and every airbase has a fair. 13 holiday looks, daily quests and a daily shop, playing with friends in one campaign, and all-new sounds.',
    captions: [
      'A holiday fair next to the airbase: a carousel, a Ferris wheel, an ice rink and stalls.',
      'Children ride the aircraft on the carousel.',
      'A new look is unveiled in the holiday hangar.',
      'Two Spitfires with string lights and ornaments over the base at night.',
      'A Christmas tree in the town.',
    ],
    sections: [
      {
        heading: 'Winter update video',
        video: { src: img('kis-video-en.mp4'), poster: img('kis-video-en.webp'), caption: 'In-game footage.' },
      },
      {
        heading: 'Snow and a fair',
        bullets: [
          'From 1 December to 15 January every map is covered in snow. It is not equally deep everywhere, and runways and aprons are cleared.',
          'Snow falls now and then, then stops; the sky turns grey while it snows.',
          'Houses have holiday lights and wreaths, the town has a Christmas tree, and the airbase has a small fair: a carousel, a Ferris wheel and an ice rink.',
          'Menus and windows are decorated too.',
          'The winter map, snowfall and decorations can be turned off in Settings → Graphics.',
        ],
      },
      {
        heading: '13 holiday looks',
        bullets: [
          'Hoarfrost, gift ribbon, snowy morning, string lights, Christmas ornaments, New Year’s Eve, reindeer and Santa’s sleigh. The ribbons, lights and ornaments come in several colours.',
          'Pick a look in Customise in the main menu. Your aircraft wears it in the air and parked on the apron.',
          'Shoot down an aircraft in the New Year’s Eve look and fireworks burst from the explosion. When a bomber carrying Santa’s sleigh goes down, a golden star opens and the presents float down on parachutes.',
        ],
      },
      {
        heading: 'Daily quests and the daily shop',
        bullets: [
          'Three quests every day: air combat, attack and base. Each finished quest earns a hangar key.',
          'You can swap one quest a day for free. A key left from yesterday can still be collected today.',
          'The daily shop has four looks each day, the same four for everyone. No random crates: you know exactly what you get. You can refresh the four once a day for free.',
          'Prices in keys: Common 1, Uncommon 2, Rare and Epic 3, Legendary 4.',
          'A welcome gift: every account gets 5 hangar keys when it enters the game, enough for your first look right away.',
          'The day turns over at midnight Turkey time. Quests and keys belong to your account.',
        ],
      },
      {
        heading: 'Play with friends',
        bullets: [
          'In the main menu: Start game → Create a room. A room holds up to 5 sides: your friends, and bots if you like.',
          'Add a friend by name or by their 6-character tag. Your tag is on your profile.',
          'Join a friend who is playing with “Join now”. If the room is full, you can watch the game.',
          'With the room option on, a player who leaves keeps their base protected until they return, for up to 24 hours. Scores count.',
          'Each account has 2 room slots, 3 for level 2 supporters.',
        ],
      },
      {
        heading: 'All-new sounds',
        bullets: [
          'Engine, gun and ambient sounds are rebuilt from real recordings.',
          'Each aircraft’s engine has its own revs and tone, and gun rates vary from burst to burst.',
          'You hear the battle from where the camera is looking; distant aircraft fall silent.',
          'Credits for the recordings are in News → “Sounds are here”.',
        ],
      },
      {
        heading: 'Life at the bases, more detailed aircraft',
        bullets: [
          'Ground crew work at the airbases: they work by the parked aircraft, a marshaller guides them, and in winter they shovel snow from the hangar doors (Medium and High quality).',
          'Aircraft models gained detail: readable panel lines, real propellers, radial engine cylinders, landing gear that sits on the ground, and detailed stores and radiators under the wings.',
          'The B-17 was rebuilt as the 1942 B-17E: a framed nose, a glazed top turret and a ball turret underneath. Its speed and guns now match the B-17E.',
        ],
      },
      {
        heading: 'Night sky',
        text: ['On holiday nights, look up at the sky now and then.'],
      },
    ],
  },
  dukkanlar: {
    title: 'Shops come to town',
    summary: 'Two new sources of income, by player request: the corner shop and the department store. The build menu now shows every building as a small model.',
    files: ['dukkan-yer-en.webp', 'dukkan-raf-en.webp'],
    captions: [
      'Placing a corner shop: each house shows its share, and the strip below shows what that spot would earn.',
      'The new build menu, Economy tab.',
    ],
    sections: [
      {
        heading: 'Corner shop and department store',
        bullets: [
          'A corner shop costs 1,200 kr and earns 20 kr a minute. A department store costs 4,200 kr and earns 60 kr a minute.',
          'Nearby houses raise the income: each house within 150 m adds 5% to a corner shop, and each house within 300 m adds 3% to a department store. An apartment block counts as three houses, and the bonus stops at 50%.',
          'A house counts only for its nearest corner shop and its nearest department store, so spreading shops across the town pays better.',
          'They stand beside a road and need no personnel.',
        ],
      },
      {
        heading: 'New build menu',
        bullets: [
          'Every building stands on a shelf as a small model. There are four tabs: Military, Homes, Economy and City.',
          'A building you cannot afford yet is an unpainted model, and one that needs research is only a line drawing. A small flag marks what you are missing right now.',
        ],
      },
    ],
  },
  sandbox: {
    title: 'You set the rules: sandbox mode is in the main game',
    summary: 'Basic sandbox mode, where you set up a campaign with your own rules, is now in the main game. It is open to level 2 and 3 supporters.',
    cover: 'sandbox-kapak-en.webp',
    files: ['sandbox-mac-en.webp', 'sandbox-rakip-en.webp', 'sandbox-kural-en.webp'],
    captions: [
      'Preset matches and the starting era: One against five, with the first jets.',
      'You pick each bot’s nation and behaviour one by one.',
      'The rules: just for you on the left, for everyone on the right.',
    ],
    sections: [
      {
        heading: 'How to open it',
        text: ['In the main menu, tap Basic sandbox mode below “Start game”, turn it on and pick your match.'],
      },
      {
        heading: 'Preset matches',
        text: ['There are five preset matches: Classic campaign, Quick war, One against five, Easy building and Unlimited air war. You can save a match of your own too.'],
      },
      {
        heading: 'What you choose',
        text: ['You choose the starting era, each bot’s nation and behaviour, your money, where your base stands and the time of day.'],
      },
      {
        heading: 'Which rules change',
        text: ['Turn on whichever you like:'],
        bullets: [
          'Building, research, production and repairs finish instantly.',
          'Fuel and ammo never run out.',
          'Building and flying aircraft needs no personnel.',
          'Everything is free.',
          'The game does not end with the last side standing; it goes on as long as you like.',
          '8× is added to the speed buttons.',
        ],
      },
      {
        heading: 'Scores',
        text: ['Only your play time goes to the leaderboard; the rest is kept in the Sandbox section of your profile.'],
      },
    ],
  },
  'ulke-secimi': {
    title: 'Five nations, five research trees',
    summary:
      'Every campaign now begins with a choice of nation: the United Kingdom, the USA, Germany, the Soviet Union or Japan. Each has its own aircraft, its own research path and its own engineering. 49 new aircraft join the game, and the Japanese aircraft are now open to everyone.',
    files: ['ulke-secimi-en.webp', 'ulke-agac-en.webp', 'ulke-hangar-en.webp'],
    captions: [
      'Choosing a nation for a new campaign: each card shows how many aircraft are in the tree and the starting fleet.',
      'Japan’s research tree: each aircraft unlocks from the previous aircraft of its own country. Cards with a yellow corner are new.',
      'Nation tabs in the hangar: the Kawanishi N1K2-J Shiden-Kai.',
    ],
    sections: [
      {
        heading: 'Choose your nation',
        text: [
          'Your starting aircraft, research tree, engineering upgrades and factory production list all come from the nation you pick.',
          'Press “Start game” for a new campaign and the five nation cards open. Air defence is shared by everyone.',
        ],
      },
      {
        heading: 'National paths and engineering',
        bullets: [
          'In the research tree, each aircraft unlocks from the previous aircraft of its own country.',
          'Engineering upgrades follow each country’s own engines and aircraft: Merlin, Daimler-Benz, Klimov, Homare… An engine upgrade only improves aircraft with that engine.',
          'Every nation has two or three upgrades of its own.',
        ],
      },
      {
        heading: 'Bots pick nations too',
        text: ['Each bot flies another nation’s aircraft and follows its own research path.'],
      },
      {
        heading: 'Starting fleets',
        bullets: [
          'United Kingdom: 22 aircraft; starts with 4 Hurricane I and 2 Blenheim IV',
          'USA: 20 aircraft; starts with 4 P-40E and 2 SBD-3',
          'Germany: 22 aircraft; starts with 4 Bf 109 E and 2 Ju 87 B',
          'Soviet Union: 20 aircraft; starts with 4 I-16 and 2 Il-2',
          'Japan: 20 aircraft; starts with 4 A6M2 Zero and 2 D3A1',
        ],
      },
      {
        heading: 'Your older campaigns',
        text: [
          'When you open a campaign that started before nations, you are asked once: switch to a nation, or carry on with the mixed tree as before. You can also pick a nation later from the pause menu.',
          'Once you switch, that nation’s aircraft are unlocked up to the step you had reached in the old tree. Other nations’ aircraft in your hangars keep flying and can be repaired and sold, but no new ones are built. The bots switch to a nation too.',
        ],
      },
      {
        heading: '49 new aircraft',
        bullets: [
          'Japan (19): Ki-43 Hayabusa, Ki-44 Shoki, Ki-61 Hien, Ki-84 Hayate, A6M5 Zero, N1K2-J Shiden-Kai, J2M3 Raiden, Ki-45 Toryu, Ki-102, D3A1 Val, D4Y3 Suisei, B5N2 Kate, B6N2 Tenzan, Ki-51 Sonia, Ki-21 Sally, Ki-67 Hiryū, G4M2 Betty, Kikka, F-86F-40 Kyokkō',
          'United Kingdom (10): Spitfire XIV, Tempest V, Hurricane IV, Sea Hurricane, Whirlwind, Beaufighter, Hornet, Meteor F.8, Attacker, Halifax',
          'Soviet Union (10): Yak-1, Yak-9P, MiG-3, LaGG-3, La-5FN, Il-4, Tu-2, Pe-8, Su-9, MiG-9',
          'Germany (8): He 112, Hs 123, Hs 129, Fw 190 D-9, Me 410, Do 217, He 177, East German MiG-15bis',
          'USA (2): F4F Wildcat, A-20 Havoc',
        ],
      },
      { text: ['Every new aircraft has its own page in the encyclopedia.'] },
    ],
  },
  'japon-ucaklari': {
    title: 'Japanese aircraft have arrived (early access)',
    summary: '19 new Japanese aircraft join the game: fighters from the Hayabusa to the Hayate, the Val and Suisei dive bombers, the Betty and Hiryū bombers, and Japan’s first jet, the Kikka. For now they are in early access.',
    captions: [
      'An N1K2-J Shiden-Kai passing close by.',
      'The Kikka, Japan’s first jet: two of them low over the river in the Canyons.',
      'Two Ki-84 Hayates over a wooded slope.',
    ],
    sections: [
      {
        heading: 'In early access for now',
        text: [
          'The new Japanese aircraft are in early access: tier 3 supporters can fly them from the early access row in the main menu. We will let you know when they open to everyone.',
        ],
      },
      {
        heading: 'Fighters',
        bullets: [
          'Mitsubishi A6M5 Zero (Model 52): the most-produced Zero; faster than the A6M2 and a better diver.',
          'Nakajima Ki-43-I Hayabusa: at low speed it out-turns even the Zero.',
          'Nakajima Ki-44-II Shoki: an interceptor with a strong climb and dive.',
          'Kawasaki Ki-61-I Hien: Japan’s only inline-engined fighter; sturdy and fast in a dive.',
          'Nakajima Ki-84-Ia Hayate: fast and agile, the Army’s best fighter.',
          'Kawanishi N1K2-J Shiden-Kai: four 20 mm cannon and automatic combat flaps.',
          'Mitsubishi J2M3 Raiden: a bomber interceptor that climbs very fast.',
          'Kawasaki Ki-45 Toryu: a twin-engined heavy fighter.',
          'North American F-86F-40 Sabre “Kyokkō”: the Japan Air Self-Defense Force’s Sabre.',
        ],
      },
      {
        heading: 'Dive bombing and ground attack',
        bullets: [
          'Aichi D3A1 “Val” and Yokosuka D4Y3 Suisei: steep, accurate dives.',
          'Mitsubishi Ki-51 “Sonia”: a sturdy attack aircraft that uses short strips.',
          'Kawasaki Ki-102b: a 57 mm cannon in the nose.',
          'Nakajima Kikka: Japan’s first jet, with a 500 or 800 kg bomb under the fuselage.',
        ],
      },
      {
        heading: 'Bombers',
        bullets: [
          'Mitsubishi G4M2 “Betty”: very long range, 20 mm cannon on top and in the tail.',
          'Mitsubishi Ki-67-I Hiryū: the fast heavy bomber of the war’s final years.',
          'Mitsubishi Ki-21-Ic “Sally”: the Army’s twin-engined heavy bomber.',
          'Nakajima B5N2 “Kate” and B6N2 Tenzan: three-seat carrier attack aircraft.',
        ],
      },
    ],
  },
  'play-test': {
    title: 'WarSimBox is coming to Google Play',
    summary: 'The closed test of the game’s Android app on Google Play is over and we’re no longer looking for testers. Thank you to everyone who took part.',
    cover: 'play-test-gorev-en.webp',
    captions: [],
    sections: [
      {
        heading: 'The closed test is over',
        text: ['Sign-up for the closed test has ended. Thank you to everyone who installed the app and tried it for 14 days.'],
      },
      {
        heading: 'What’s in the app?',
        bullets: [
          'The same game as the website: log in with your account and your saves and scores are the same on both.',
          'It opens full screen with no address bar, from the icon on your phone’s home screen.',
          'Nothing changes on iPhone or computers: the game stays playable at warsimbox.com.',
        ],
      },
    ],
  },
  'kanyon-herkese': {
    title: 'The Canyons are now open to everyone',
    summary: 'The third map is out of early access: anyone can pick the Canyons for a new campaign. Bases are no longer founded at the foot of rock towers, and aircraft fly around the towers and start climbing over ridges in time.',
    captions: [
      'The river at the bottom of the canyon at sunset.',
      'Two rock towers in the monument valley, with the sun setting behind them.',
      'From the air: the river and side canyons cutting through the plateaus.',
      'Two B-57Bs fly low past the rock towers.',
    ],
    sections: [
      {
        heading: 'Open to everyone',
        text: [
          'The Canyons are no longer in early access. Just pick Canyonlands as the map when you start a new campaign; no supporter level needed.',
          'Thanks to everyone who played the map in early access and sent bug reports and ideas.',
        ],
      },
      {
        heading: 'Bases and rock towers',
        bullets: [
          'At the start of a campaign, main bases are no longer founded at the foot of a rock tower or where a tower stands in the runway’s approach or departure path.',
          'The same rule applies when you build your own base: the game warns you if a tower stands next to the runway or in its approach path. Rotate the runway with R and try another direction.',
          'Bots found their bases by the same rule.',
        ],
      },
      {
        heading: 'Aircraft see obstacles better',
        text: [
          'Aircraft now take their own climb performance into account for the terrain and towers ahead. A heavily loaded bomber and a light fighter each decide by how well they can climb over the ridge or tower in front of them.',
        ],
        bullets: [
          'They fly around a tower they can’t clear, and start climbing over ridges in time.',
          'In low-level attacks, the number of aircraft hitting the rocks dropped to about a quarter, both in the Canyons and on the Mainland.',
          'Crashes haven’t disappeared entirely. The odd pilot error adds to the game’s realism; it will become rarer later with experience and modifications.',
        ],
      },
    ],
  },
  'agaclar-kanyon': {
    title: 'New trees and a big step for the Canyons',
    summary: 'Trees on every map have been rebuilt: oak, linden, elm and spruce with real branches and leaves. The Canyons get saguaros, palo verdes and desert shrubs; rock pillars nearly doubled, and the river and slopes were redone.',
    captions: [
      'A wooded hillside on the Mainland: broadleaf trees, spruces and their shadows.',
      'Up close: trunk, limbs and clusters of leaves at the branch tips.',
      'The Sonoran flats in the Canyons: saguaro, creosote, brittlebush and palo verde, with their shadows.',
      'The river at the bottom of the canyon: soft banks, green-blue water and trees along the shore.',
    ],
    sections: [
      {
        heading: 'New trees (all maps)',
        text: [
          'The old trees were a few simple shapes stuck together. The new ones are built like real trees: the trunk flares at the roots and splits into limbs and branches, leaves sit in clusters at the branch tips, and you can see branches between them.',
        ],
        bullets: [
          'Four kinds: a wide-spreading oak, a single-trunk linden, a dome-shaped elm and a spruce with layers of drooping branches.',
          'On Medium and High quality. On Low the trees stay as they were, so phone performance is unchanged.',
          'Trees, cacti and shrubs now cast sun shadows (High quality, with Sun shadows on).',
          'Settings → Graphics → Plant distance: choose how far away detailed trees and plants appear (Near, Far, Very far). The levels are now further apart, and the setting also decides how far away shadows show: Near for weaker phones, Very far for strong computers.',
        ],
      },
      {
        heading: 'Canyons',
        bullets: [
          'Sonoran Desert plants: giant saguaro cacti, green-barked palo verde trees, creosote, yellow-flowered brittlebush, teddy bear cholla, prickly pear and yucca. Juniper, piñon pine and sagebrush on the high plateaus.',
          'Plants grow in patches and are now much denser: saguaro forests on the Sonoran flats, juniper and piñon woodland on the plateaus and basins. Scrub shows from afar too.',
          'Rock pillars went up from 117 to 206.',
          'The river was redone: soft banks, green-blue water and a strip of trees along the shore. The jagged spikes and the bluish strip are gone.',
          'Rock layers on the canyon slopes blend into each other more softly.',
          'The "in development" notice when entering the map has been removed.',
        ],
      },
      {
        heading: 'Early access and supporter levels',
        buy: true,
        text: [
          'The Canyons are still in early access: campaigns are open to level 3 supporters for now and will open to everyone when the map is finished. Anyone can pick the map in the main menu and look around in the background.',
          'Early access isn’t only for the Canyons. New maps and features from now on will come to early access first, and we will keep adding new perks to the supporter levels.',
        ],
        bullets: [
          'Level 1 ($3): bronze badge, +50% contribution points from feedback, skip promo breaks right away.',
          'Level 2 ($7): silver badge, +1 save slot, +100% contribution points, promo break every 45 minutes.',
          'Level 3 ($10): gold badge, +2 save slots, +150% contribution points, no promo breaks and early access: play the Canyons and upcoming features before everyone else.',
          'A one-time payment, not a subscription. Levels add up: moving up, you pay only the difference.',
          'From the Supporter pack button in the main menu or from your Profile.',
        ],
      },
    ],
  },
  'ucak-satisi': {
    title: 'You can sell your aircraft',
    summary: 'Aircraft you no longer need can now be sold or scrapped from the Production menu. A third of the build cost goes back to your treasury for each one.',
    cover: 'satis-kapak-en.webp',
    files: [],
    captions: [],
    sections: [
      {
        heading: 'How to sell',
        bullets: [
          'In the Production menu, every type with ready aircraft in your hangars has a Sell row below its Build row.',
          'Pick how many to sell with − and + or type the number, tap Sell, then tap Confirm.',
          'A third of the build cost comes back for each aircraft; damage and wear make no difference.',
          'Only aircraft standing ready in a hangar are sold. Aircraft in the air, taking off or on the production line are left alone.',
          'The aircraft\'s ground crew is freed at once and can look after another aircraft.',
        ],
      },
    ],
  },
  'gorev-planlayici': {
    title: 'The mission planner is redone',
    summary: 'The mission plan has been rebuilt: targets are picked on a map, aircraft and escorts are added from a window with pictures, and every aircraft gets just enough fuel for the mission. Approach direction, custom loading with separate left and right pylons, repeating missions and a mission history are new too. Bots now launch large raids.',
    cover: 'planlama-kapak-en.webp',
    files: ['planlama-plan-en.webp', 'planlama-yuk-en.webp', 'planlama-onleme-en.webp', 'planlama-gecmis-en.webp'],
    captions: [
      'The new plan page: each aircraft has its load and fuel right below it, and the escort works the same way.',
      'Custom loading: the aircraft seen from the front with its pylons; left and right pylons are loaded separately.',
      'Intercept: enemy flights seen by radar, on the map and in a list.',
      'Mission history: tap an earlier mission and its settings are applied to the plan.',
    ],
    sections: [
      {
        heading: 'A simpler plan',
        bullets: [
          'The plan page shows only the mission, the aircraft, the target and the flight; the details are in pop-up windows.',
          'Aircraft and escorts are added from the "Add aircraft" and "Add escort" windows, with large picture cards. You can still change the numbers in the plan.',
          'The left and right panels, the top bar and the hint line now have a dark, semi-transparent look.',
          'Fighter sweep is gone: patrol and intercept did the same job. Base transfers are now in the base panel: "Send to another base".',
        ],
      },
      {
        heading: 'Targets on the map',
        bullets: [
          'Patrol: tap the centre of the area on the map, set the diameter with the slider and enter the number of laps. The map pans and zooms.',
          'Intercept: enemy flights seen by your radar, observers and flights are red triangles on the map, with a list of their distance and altitude.',
          'Bombing and ground attack: enemy structures are red squares, flak batteries orange diamonds with range rings. The list shows how much flak is near each structure.',
          'Approach direction: tap the line from the base to the target and drag the handle. The flight runs in from that side, so you can take it around the flak.',
        ],
      },
      {
        heading: 'Loads and fuel',
        bullets: [
          'The load window shows each preset’s bomb weight, speed loss, range and effect on this mission’s chance of success.',
          'Custom loading: the aircraft seen from the front with its pylons. Tap a pylon to see what fits there; left and right pylons are loaded separately. Each aircraft has its own pylons and load limits.',
          'Fuel is on each aircraft’s row: it takes off with just enough for the mission, and you can add more. Bombers and escorts are worked out by their own tanks and consumption. If the tanks are not enough, take-off is blocked.',
        ],
      },
      {
        heading: 'Repeat and history',
        bullets: [
          '"Repeat when the mission ends": once the flight lands and the aircraft are serviced, the same mission takes off again. It stops when the target is destroyed or when you press "Stop repeating" under Active missions.',
          '"History" at the top of the mission plan: tap one of your earlier missions and its aircraft, loads, fuel, target and approach come back into the plan as they were.',
          'If the base does not have enough aircraft, that mission cannot be picked. If the target is gone, the settings still come back and you choose a new target.',
        ],
      },
      {
        heading: 'Bots launch large raids',
        bullets: [
          'As the war goes on, bots gather their strike aircraft every 20–30 minutes and send them from all their bases at the same target.',
          'They now use heavy bombers too. Plan your air defence and patrols for it.',
        ],
      },
    ],
  },
  kanyonlar: {
    title: 'New map: Canyonlands (early access)',
    summary: 'A third map is coming: stepped plateaus, a deep river canyon, a maze of side canyons and valleys full of red rock pillars. Canyonlands is in development; anyone can look around it in the main menu, and campaigns are open to level 3 supporters for now.',
    captions: [
      'A plateau edge: slopes stepping down layer by layer, with the main canyon beyond.',
      'The river winding along the floor of the main canyon ends in a lake to the east.',
      'Monument valley: rock pillars rising alone from a red sand basin.',
    ],
    sections: [
      {
        heading: 'Canyonlands',
        text: [
          'After Mainland and Archipelago, the third map: a dry, high and rocky desert country.',
        ],
        bullets: [
          'Stepped plateaus between 820 and 1,300 m, their edges stepping down layer by layer.',
          'A deep main canyon winding through the middle, with a river on its floor and a lake to the east.',
          'A maze of side canyons opening onto the main canyon.',
          'Monument valleys: low red sand basins with rock pillars, mesas and spire clusters rising from them.',
          'Juniper on the plateaus, sagebrush in the basins.',
        ],
      },
      {
        heading: 'The terrain changes the fight',
        bullets: [
          'Canyon walls can hide low-flying aircraft from radar: a flight below the radar horizon only shows up when it gets close.',
          'Flat ground for a base is scarce: you have to choose between plateaus and basins.',
          'Placing anti-aircraft guns on a hill or a plateau edge changes their view and reach.',
        ],
      },
      {
        heading: 'Early access',
        text: [
          'Canyonlands is still in development. The map is open to everyone in the main menu: select it and look around it in the background. Starting a campaign is open to level 3 supporters for now; when it is finished it opens to everyone.',
          'Because it is in development the map may change, and saves on this map may not open in later versions.',
        ],
      },
      {
        heading: 'Supporter levels',
        buy: true,
        bullets: [
          'Levels now have fixed, one-time prices: level 1 is $3, level 2 is $7, level 3 is $10. Moving up, you pay only the difference.',
          'The supporter window compares the levels side by side: badge, save slots, daily feedback messages and early access.',
          'Level 3’s new perk is early access: you play maps and features in development before everyone else.',
        ],
      },
      {
        heading: 'Fixes',
        bullets: [
          'In the main menu, start positions and the "New positions" button now show at every map size.',
          'The camera and aircraft no longer leave the map.',
        ],
      },
    ],
  },
  'katki-puani': {
    title: 'Report bugs, send suggestions: earn contribution points and ranks',
    summary: 'The feedback window is new. Choose whether your message is a bug report or a suggestion and ask for it to be reviewed. Verified bug reports and accepted suggestions earn you contribution points, and your points take you up through the ranks.',
    files: ['katki-tur-en.webp', 'katki-soru-en.webp'],
    captions: [
      'First choose the type of your message: bug report or suggestion.',
      'When you tap Send, you are asked whether you want it reviewed.',
    ],
    sections: [
      {
        heading: 'How it works',
        bullets: [
          'Open Feedback from the main menu or the in-game menu and choose the type of your message: Bug report or Suggestion.',
          'When you tap Send, you are asked "Should we review it?". Say yes and we read your message and decide.',
          'If the bug is verified or your suggestion is accepted, you earn contribution points. You keep earning when the bug is fixed or the suggestion makes it into the game.',
          'The result comes to you by email, and you can see the status of your messages in your Profile.',
          'You need to be logged in with an account that has an email to send feedback.',
        ],
      },
      {
        heading: 'Ranks',
        bullets: [
          'Your first approved message gives you your first rank badge: Hangar apprentice.',
          'There are 13 ranks, each with its own badge. The next rank is a surprise: its name and badge only appear when you reach it.',
          'Your badge shows in your Profile and next to your name on the leaderboards. The bar in your Profile shows how far the next rank is.',
          'If several players report the same bug or suggestion, the points go to whoever sent it first.',
        ],
      },
    ],
  },
  'uc-bombardiman': {
    title: 'Three new jet bombers: Tu-14, B-57B and Ar 234 C-3',
    summary: 'Three jet bombers join the research tree. All three were built from real drawings and photos, and their bomb bay doors, brakes and turrets work in the game.',
    sections: [
      {
        heading: 'New aircraft',
        bullets: [
          'Tu-14: unlocks after the Il-28. The bomb bay doors open on the bomb run, and the tail gunner\'s twin-cannon turret tracks its target.',
          'B-57B: unlocks after the Canberra and the axial-flow compressor. The rotating bomb door swings its 8 bombs out, and finger brakes rise from the wings with the airbrakes.',
          'Ar 234 C-3: unlocks after the Ar 234 and has four engines. Its takeoff rockets burn for 30 seconds, then drop away on parachutes.',
        ],
      },
      {
        heading: 'Fixes',
        bullets: [
          'Bombs and drop tanks now hang from their pylons instead of floating under the aircraft.',
          'Jet landing gear no longer pokes through the top of the wing as it retracts.',
          'Heavy bombers no longer climb while descending to land, so they land sooner.',
          'Every member of two- and three-seat crews now shows in the cockpit.',
        ],
      },
      {
        video: { src: img('3ucak.mp4'), poster: img('3ucak-poster.webp'), caption: '' },
      },
    ],
  },
  'hasar-duman': {
    title: 'Aircraft now break apart: new damage, smoke and explosions',
    summary: 'An aircraft that loses a wing or its tail now breaks apart along its own model, and an aircraft that explodes in mid-air scatters its pieces. Smoke leaves an unbroken trail, flak bursts hang in the sky and downed aircraft burn on the ground. Problems reported by players are fixed too.',
    files: ['hasar-kiyas-en.webp', 'hasar-kanat.webp', 'hasar-motor.webp', 'hasar-flak.webp'],
    captions: [
      'Mid-air explosion: old on the left, new on the right.',
      'A He 111 loses a wing: the wing falls away with its engine and propeller.',
      'A He 111 with a burning engine: the flame streams back, the smoke turns from brown to black.',
      'Flak bursts hanging around a bomber formation.',
    ],
    sections: [
      {
        heading: 'Breaking apart',
        bullets: [
          'When a wing comes off, it falls away with its engine and propeller and the aircraft rolls the other way. When the tail comes off, the tail unit separates.',
          'An aircraft that explodes in mid-air scatters its fuselage, wings, tail and propeller. Burning pieces leave smoke trails behind them.',
          'The pieces keep the aircraft’s own paint. The fuselage falls fast, a wing flutters down like a leaf, and pieces explode when they hit the ground.',
        ],
      },
      {
        heading: 'Smoke, fire and explosions',
        bullets: [
          'Smoke is now an unbroken trail instead of separate puffs. Flames stream back and flicker from the engine or the wing root; a fuel leak leaves its own white trail.',
          'Mid-air explosions: a flash, a fireball, sparks and a cloud that hangs for half a minute.',
          'Flak bursts stay in the sky for up to 20 seconds. A flak hit throws sparks and small pieces off the aircraft.',
          'A crashed aircraft burns for a while and its smoke column leans with the wind. Debris pieces are bent metal sheets, not boxes.',
          'How long clouds and fires last depends on graphics quality, so phones keep their frame rate.',
        ],
      },
      {
        heading: 'Fixed after player reports',
        text: ['Thank you to the players who wrote to us.'],
        bullets: [
          'Flights no longer turn back as a whole: an aircraft low on fuel returns alone and the rest stay on the mission. After the target goes down, the flight patrols its area for 3 minutes. The reason for returning is shown on screen.',
          'An anti-aircraft battery’s panel shows how many aircraft it has hit and shot down.',
          'Flights heading for a target guarded by anti-aircraft guns no longer circle the battery; they reach the target.',
          'Jets now turn-fight other jets more often and shoot them down more often. Jets attack defended bombers in slashing passes instead of sitting in front of the tail gunner.',
        ],
      },
    ],
  },
  'modeller-doku': {
    title: 'Aircraft and flak guns get new textures',
    summary: 'All 51 aircraft in the research tree and all 15 anti-aircraft guns are now textured, with paint, rivets and wear. When the guns fire, flame and smoke leave the muzzle and dust rises around the heavy guns.',
    captions: [
      'The Bofors 40 mm in the hangar: old texture on the left, new on the right.',
      'A textured 8.8 cm Flak in its battery, just after firing.',
    ],
    sections: [
      {
        heading: 'Aircraft',
        bullets: [
          'All 51 aircraft in the research tree, and the MiG-15, have new textures: panel lines, rivets, cowling fasteners, and rib tapes on fabric-covered control surfaces.',
          'Camouflage follows the period schemes: wavy Dark Earth and Dark Green on RAF aircraft, splinter patterns and mottling on German ones. Upper surfaces are sun-faded, oil streaks run under the engine, and paint has worn off walkways and leading edges.',
          'The aircraft keep their shape, flight model and damage. Zoomed out, an aircraft switches to a simpler model and returns to full detail as you zoom in, so the frame rate holds.',
        ],
      },
      {
        heading: 'Anti-aircraft guns',
        bullets: [
          'All 15 guns are textured: steel shows through worn paint on the edges, upper surfaces are faded, rain streaks run down the sides, dirt sits in the crevices and dust on the base. Ammunition boxes show wood grain; shell cases are tarnished brass.',
          'Box and plate edges are now rounded and catch the light like real metal. Each gun keeps its army’s documented colour.',
          'The hangar showroom, the encyclopedia and the production list show the new look too.',
        ],
      },
      {
        heading: 'Guns that fire',
        bullets: [
          'Medium and heavy guns now throw flame and smoke from the muzzle, scaled to the calibre, and heavy guns raise dust around them when they fire. Before, there was only a small flash, and the 8.8 cm looked as if it was not firing at all.',
          'In the hangar showroom the flame also stretches along the barrel.',
        ],
      },
      {
        heading: 'Which settings show them?',
        bullets: [
          'Textured models appear at Medium and High quality and in the hangar. At Low quality the simple models stay, so phones keep running smoothly.',
          'An aircraft or gun downloads its textures the first time it comes on screen; until then the simple model is shown. Offline, the game uses the simple models.',
        ],
      },
      {
        heading: 'More visual updates',
        bullets: [
          'At High quality, buildings and parked aircraft cast sun shadows when you zoom in (Settings → Graphics → Sun shadows).',
          'Farms on the map have been rebuilt with barns, silos, coops and orchards. Rocks, bombs and rockets, and base and factory details have been renewed too; buildings under construction rise from the ground inside their scaffolding.',
        ],
      },
    ],
  },
  'ayarlar-takilma': {
    title: 'New settings, and the game tells you when it stutters',
    summary: 'Settings are now split into tabs, and every line says what it does. If the game stutters on your device, it suggests lowering a graphics setting.',
    cover: 'ayarlar-en.webp',
    files: ['takilma-en.webp'],
    captions: ['The suggestion shown when the game stutters.'],
    sections: [
      {
        heading: 'A new settings window',
        bullets: [
          'Settings come in five tabs: Graphics, Sound, Map, Info panel and Game. Every setting has an icon and a short description; each info panel line says what it shows.',
          'Tap anywhere on a line to switch it on or off. Quality and resolution are picked with a single tap, with a note on what each one changes.',
          'Options not available at the chosen quality (clouds on Low, sun shadows below High) are shown faded.',
          'Trees, rocks and settlements, and smoke and explosions, moved to the Graphics tab because they affect the frame rate.',
        ],
      },
      {
        heading: 'A suggestion when the game stutters',
        bullets: [
          'The game watches the frame rate during a campaign. If it runs poorly for 20 seconds, it suggests lowering a graphics setting by one step: High to Medium, Medium to Low; at Low, first the resolution, then the trees.',
          'Choose “Open graphics settings” and the settings open with the suggested option marked; pick whatever you like.',
          '“Not now” silences the suggestion for 10 minutes; “Don’t ask again” stops it on this device.',
        ],
      },
    ],
  },
  'kasaba-itfaiye': {
    title: 'A town takes shape: roads, fire crews and ground staff',
    summary: 'Each side now starts a campaign with a town hall and a main street. Homes provide residents; aircraft need ground crew, and fire crews reach damaged buildings by road.',
    cover: 'kasaba-kapak.webp',
    files: ['kasaba.webp', 'itfaiye.webp'],
    captions: [
      'New town roads and homes built alongside them.',
      'The fire station upgraded to level three.',
    ],
    sections: [
      {
        heading: 'Roads and towns',
        bullets: [
          'Each side starts a campaign with a town hall and the main street running from it. Homes must now be built beside a road; you can extend existing roads to make new streets.',
          'As the town grows, houses and apartment blocks provide residents. The town screen shows income and a breakdown of your personnel.',
        ],
      },
      {
        heading: 'Aircraft ground crew',
        bullets: [
          'Each aircraft needs one ground crew member. They are separate from flight crews and come from your homes; a ground crew member is assigned when an aircraft enters production.',
          'You cannot order another aircraft when ground crew are short. Older saves receive the homes they need for free so you can keep using your existing aircraft.',
        ],
      },
      {
        heading: 'Fire crews on the road',
        bullets: [
          'The fire station is staffed by residents. Its crews travel to and repair damaged buildings they can reach by road.',
          'Fire crews repair buildings for half the cost of manual repairs. You can upgrade the station as your town grows.',
        ],
      },
      {
        heading: 'More detail on the map',
        bullets: [
          'Campaign maps now have small villages, farmhouses, ruined homes and abandoned mines. These are visual details and do not affect the game economy.',
        ],
      },
      {
        heading: 'City update video',
        video: {
          src: img('city-update.mp4'),
          poster: img('city-update-poster.webp'),
          caption: 'Towns, roads and fire stations (in-game footage).',
        },
      },
    ],
  },
  'ogretici-konular': {
    title: 'The tutorial now comes in topics',
    summary: 'Open any topic from inside the game and watch just that part. The steps now fly the camera to your own buildings and wait for you to tap.',
    cover: 'ogretici-konu-en.jpg',
    files: ['ogretici-adim-en.jpg'],
    captions: ['Money and treasury: the camera flies to your mine and you open the treasury from the left panel.'],
    sections: [
      {
        heading: 'Topic list',
        bullets: [
          'Tutorial is the leftmost button on the top bar (just a book icon on phones); it is in the pause menu too.',
          'Seven topics: map and camera, planning and launching a mission, money and treasury, building and personnel, production and anti-aircraft guns, research and hangar, enemies and war.',
          'Pick a topic and only its steps are shown, inside your current campaign. When it ends the list opens again and the topic is marked as watched.',
          'Each topic lists its steps underneath; the search box finds what you need (mine, radar, take-off…).',
          'The game pauses while the list is open and carries on at the same speed when you close it.',
        ],
      },
      {
        heading: 'More hands-on steps',
        bullets: [
          'The steps are more than text: the camera flies to your mine, factory or battery on the map, you tap it and open the matching window from the left panel.',
          'Batch production and "Repeat when done", the research tabs, cards and dossier, and going to a target from the enemy list are shown step by step too.',
          'The full tutorial in your first campaign includes these steps; you can skip any part.',
          '"Skip step" and "Close" are easier to tap on phones.',
        ],
      },
    ],
  },
  'me262-u4': {
    title: 'New aircraft: Me 262 A-1a/U4',
    summary: 'The Me 262 with a single 50 mm cannon in its nose joins the research tree: it fires on bomber formations from beyond the reach of their gunners. Both Me 262 models have also been rebuilt.',
    captions: [
      'Me 262 A-1a/U4: the 50 mm barrel sticks out about two metres beyond the nose.',
      'Me 262 A-1a: new paint and a low canopy that sits into the fuselage.',
    ],
    sections: [
      {
        heading: 'Me 262 A-1a/U4',
        bullets: [
          'A trial version of the Me 262 with a single 50 mm Mauser MK 214 A in place of the four 30 mm cannon in the nose. Two aircraft were converted and tested in the spring of 1945.',
          'The cannon fires 150 rounds a minute at a muzzle velocity of 920 m/s; the aircraft carries about 30 rounds.',
          'Every hit does heavy damage. With its slow rate of fire it is weak against fighters.',
          'Airframe and engines are those of the Me 262; the cannon and its ammunition add about 250 kg.',
          'It comes after the Me 262 in the research tree and has its own page in the encyclopedia.',
        ],
      },
      {
        heading: 'Stand-off fire',
        bullets: [
          'The U4 closes in from behind on the nearest bomber of the box and fires from beyond the reach of its gunners.',
          'It breaks away before entering their range, gets behind again and takes the next shot.',
          'Every round is heard on its own, and it leaves from the tip of the long barrel.',
        ],
      },
      {
        video: { src: img('me262.mp4'), poster: img('me262-video.jpg'), caption: 'The Me 262 and the U4 against bomber formations at dawn (in-game footage).' },
      },
      {
        heading: 'Both Me 262 models rebuilt',
        bullets: [
          'New paint: dense dark green and brown mottles over the light sides, worn paint at panel joints and leading edges.',
          'The surface no longer has the same sheen everywhere: some areas are matt, some slightly glossy, and the aircraft is a little darker. The plastic look is gone.',
          'The cockpit has been rebuilt: the canopy is lower and spreads into the fuselage, sitting as a continuation of it as on the real aircraft.',
        ],
      },
    ],
  },
  'kayit-yerleri': {
    title: 'Saves now have 4 slots',
    summary: 'Every account has 4 save slots. Autosave writes to its own slot, and you choose the slot when you save. Players with more saves have a week to tidy up.',
    cover: 'kayit-en.jpg',
    files: ['kayit-uyari-en.jpg'],
    captions: ['Accounts with too many saves see this notice every time they sign in.'],
    sections: [
      {
        heading: 'Save slots',
        bullets: [
          'Every account has 4 save slots, one save in each.',
          'Use Menu → Save and pick a slot. An empty slot saves straight away; you are asked before a full slot is overwritten.',
          'The Saves list shows the 4 slots in order, empty ones too.',
        ],
      },
      {
        heading: 'Autosave',
        bullets: [
          'The game still autosaves every 5 minutes.',
          'An autosave replaces the previous autosave of the game with the same name. If you start under a new name, it goes to slot 4 first, or to an empty slot if 4 is taken.',
          'If there is no free slot, you are told before the game starts: delete a save, or play without autosave. If a slot frees up during the game, autosave starts by itself.',
        ],
      },
      {
        heading: 'If you have more saves',
        bullets: [
          'If you had more than 4 saves before this change, a notice appears every time you sign in. Your old saves are listed in their own section in Saves.',
          'Delete the ones you don’t need. If you still have more than 4 one week after the notice, all but your newest 4 are deleted automatically, and the rest move into the slots.',
          'With 4 saves or fewer there is nothing to do: your saves have already been placed in the slots.',
        ],
      },
    ],
  },
  'ansiklopedi-hava': {
    title: 'Encyclopedia renewed: air defence, search and a steel look',
    summary: 'The encyclopedia now has pages for 10 anti-aircraft guns too. Search and sorting on the list pages, a new steel look, and more realistic aircraft finishes in the game as well.',
    cover: 'ansiklopedi2-en.jpg',
    files: ['ansiklopedi2-liste-en.jpg', 'ansiklopedi2-arama-en.jpg'],
    captions: [
      'Air defence: light, medium and heavy anti-aircraft guns.',
      'Search and sorting: type a name, short name, country or year; sort by year, name or speed.',
    ],
    sections: [
      {
        text: [
          'warsimbox.com/en/encyclopedia has been renewed: alongside the aircraft, it now covers the anti-aircraft guns too.',
        ],
      },
      {
        heading: 'Air defence section',
        bullets: [
          'From the M2 Browning to the 12.8 cm Flak 40, each of the game’s 10 anti-aircraft weapons has its own page: history, key facts and an image of the in-game model.',
          'In WarSimBox section: the gun’s in-game range, effective ceiling, practical rate of fire, the shell’s time to ceiling and how it is unlocked in research.',
          'In the hangar’s Air defence section, each gun now has a “Read its history in the encyclopedia” link.',
        ],
      },
      {
        heading: 'Search and sorting',
        bullets: [
          'A search box on the list pages: type a name, short name (bf109, p51), country, role or year.',
          'Sort aircraft by year, name or top speed, and guns by year, name or calibre.',
        ],
      },
      {
        heading: 'New look',
        bullets: [
          'The encyclopedia now has the game’s steel look: a diamond-plate top bar, metal cards and a hangar behind the aircraft.',
          'On the cards the aircraft are now closer and face right.',
          'A new scrollbar on the right that matches the theme.',
        ],
      },
      {
        heading: 'Aircraft finishes (in the game too)',
        bullets: [
          'Unpainted aircraft (P-51D, B-17G, MiG-15…) are no longer white but silver, as in reality: a sharper shine and panels in different tones.',
          'On painted aircraft the panels have faded differently and there are faint dirt streaks along the airflow; the plastic-like sheen of matte paint is gone.',
          'The Vampire FB.5 now wears the RAF camouflage of the 1950s: Dark Green and Dark Sea Grey on top, PRU Blue underneath.',
          'Landing gear fixed: on fighters like the P-51 and P-47 the gear doors no longer hang away from the leg, and on bombers such as the B-17 and Lancaster the leg now forks around the tyre instead of passing through it.',
        ],
      },
    ],
  },
  'hava-savunmasi': {
    title: 'Air defence renewed: real guns and a new research line',
    summary: 'Anti-aircraft guns are now real systems: 10 guns from the M2 to the 12.8 cm Flak 40, their own research line, factory production, gun pits at each battery and their own section in the hangar.',
    files: ['hava-yuva-en.jpg', 'hava-pano-en.jpg', 'hava-hangar-en.jpg'],
    captions: [
      'Gun pit: the gun fitted now and the guns in stock.',
      'The air defence board in research: light, medium and heavy guns, fire control, fortification and warning.',
      'Air defence in the hangar: the gun turns and fires at its real rhythm, with a range and ceiling chart beside it.',
    ],
    sections: [
      {
        heading: 'Real guns',
        bullets: [
          'Batteries now use 10 real systems: M2 Browning, 2 cm Flak 38, Oerlikon 20 mm, 2 cm Flakvierling 38, 3.7 cm Flak 36, Bofors 40 mm L/60, 8.8 cm Flak 36, 90 mm M1, 8.8 cm Flak 41 and 12.8 cm Flak 40.',
          'The Oerlikon, 90 mm M1 and Flak 41 are new. The older guns’ models were also rebuilt from photographs.',
          'Shells now slow down in flight; magazines, clips and practical rate of fire come from real data. An 8.8 cm shell takes about 20 seconds to reach 8 km, so it can miss an aircraft that changes course.',
        ],
      },
      {
        heading: 'New battery system',
        bullets: [
          'A new battery starts with 2 gun pits and 12.7 mm M2s.',
          'Research a gun and build as many as you like at a factory; finished guns go into stock.',
          'Tap a battery, pick a pit and fit a gun from stock. The removed gun returns to stock; the pit cannot fire while fitting.',
          'Upgrading raises the battery to 4 pits. Mix guns however you like.',
          'Fortification II and III no longer add pits; they reduce bomb and rocket damage by 15% and 30%.',
        ],
      },
      {
        heading: 'Research and hangar',
        bullets: [
          'Air defence is now a separate third line, progressing at the same time as aircraft programmes and engineering. Radars are on this board too.',
          'The hangar has a new Air defence section: the gun turns, raises its barrel and fires at its real rhythm. Calibre, shell, range and ceiling data are there.',
        ],
      },
      {
        heading: 'Opponents',
        bullets: [
          'Bots also fit better guns to their batteries.',
          'They do not answer every raid with the same fighters in the same numbers, and they can be caught unprepared.',
        ],
      },
      {
        heading: 'Old saves',
        bullets: [
          'Guns and extra pits in your saves are kept. Air defence research in progress moves to the new line.',
        ],
      },
    ],
  },
  'uretim-celik': {
    title: 'Production menu, steel look and a real-time counter',
    summary: 'All aircraft and guns are in one production list. Production, Research, Hangar and News have a new steel look. The game counter no longer speeds up, and menus are easier on phones.',
    cover: 'uretim-en.jpg',
    files: ['celik-arastirma-en.jpg', 'celik-hangar-en.jpg'],
    captions: [
      'The research board: the colour of the silhouette and card shows the state.',
      'The hangar: the aircraft now stands under roof trusses on a concrete floor.',
    ],
    sections: [
      {
        heading: 'Production menu',
        bullets: [
          'All aircraft and anti-aircraft guns are in one list of long rows: model, data, how many are in service and on the line, time left.',
          'Batch production: choose the number with − and +, then tap "Build". The line holds up to 30 orders.',
          'A slow flow runs across the row in production. It is hidden when visual effects are off.',
          'Types not yet researched are grey and locked; tapping one takes you to its research.',
          'The top bar has a Factory button and the U key. Tapping a factory beside a base is also easy now.',
        ],
      },
      {
        heading: 'Steel look',
        bullets: [
          'Production, Gun pit, Research, Hangar and News have moved to a heavy metal look: dark green to black from left to right, with tread plate headers.',
          'On the research board, green cards are done, bright ones can start, amber ones are in progress and grey ones are waiting for prerequisites.',
        ],
      },
      {
        heading: 'Real-time counter',
        bullets: [
          'The game time beside the clock is no longer affected by speed-ups and stops when you pause. The event log and save names show this time too.',
          'The time of day and build times still follow game speed. In old saves the counter carries on from where it was.',
        ],
      },
      {
        heading: 'Easier on phones',
        bullets: [
          'Buttons in the new windows are larger, with more room between "+" and "Build".',
          'Research no longer freezes on first opening, and the production list opens right away.',
          'While a window is open, the game behind it is drawn less often, so lists scroll smoothly.',
        ],
      },
      {
        heading: 'Tutorial',
        bullets: [
          'The tutorial now also covers the production menu, fitting guns, the three research lines and the hangar.',
        ],
      },
    ],
  },
  pervaneliler: {
    title: 'All propeller aircraft renewed',
    summary: 'All 40 propeller aircraft in the research tree were rebuilt from drawings: from the Hurricane to the B-29, each has its own fuselage, wing and landing gear. Control surfaces move and the gear folds.',
    captions: [
      'Fighters and attack aircraft: each one’s shape comes from its own drawing.',
      'Bombers: glazed noses, turrets and engine nacelles.',
    ],
    sections: [
      {
        heading: 'New models',
        bullets: [
          'All propeller aircraft were rebuilt from three-view drawings, with dimensions taken from the drawings and the aircraft’s known measurements.',
          'Each has its own details: the Stuka’s inverted gull wing and wheel spats, the Corsair’s bent wing, the P-38’s twin booms, the I-16’s open cockpit, the Zero’s long canopy, the Sea Fury’s five-blade propeller.',
          'On bombers, turrets now sit in their real places on the model, and that’s where the bullets come from.',
          'The details show best at Medium and High graphics quality. On Low the shape is the same but drawn more simply.',
        ],
      },
      {
        heading: 'Moving parts',
        bullets: [
          'Ailerons, elevators and rudders move with the aircraft’s manoeuvres, and flaps come down.',
          'The landing gear retracts after takeoff in each aircraft’s real direction: inward, outward, backward or forward. The Stuka’s gear is fixed, as it was on the real aircraft.',
          'Dive bombers open their dive brakes.',
          'Navigation lights glow red on the left wing and green on the right.',
        ],
      },
      {
        heading: 'On the ground',
        bullets: [
          'Tailwheel aircraft sit on their tails on the runway and when parked, each at an angle from its own measurements.',
          'The Hurricane Mk I’s length was corrected to 9.58 m. The encyclopedia pictures were also made from the new models.',
        ],
      },
    ],
  },
  jetler: {
    title: 'Jets rebuilt from real drawings, air bases renewed',
    summary: 'All 11 jets in the research tree were rebuilt from three-view drawings: control surfaces move and the landing gear folds into the airframe. Air bases now have open hangars and night lights.',
    captions: [
      'The 11 renewed jets: Me 262, Meteor, He 162, Ar 234, Vampire, F-80, F-84, F-86, MiG-15, Canberra and Il-28.',
      'A MiG-15 just after takeoff: the gear is folding into the airframe.',
      'A MiG-15 waiting at night in a hangar with its doors open.',
    ],
    sections: [
      {
        heading: 'The renewed jets',
        text: [
          'Me 262, Meteor F.3, He 162, Ar 234, Vampire, F-80C, F-84G, F-86F, MiG-15, Canberra and Il-28. Dimensions were read from real three-view drawings and the results compared with photographs.',
        ],
        bullets: [
          'Fuselage, canopy, air intakes and exhausts were built from scratch. Each aircraft has its own details: the Ar 234’s glazed nose, the F-84’s wingtip tanks, the Vampire’s tail booms, the Il-28’s gunner’s cabin.',
          'Ailerons, flaps, elevators and rudders move with the aircraft’s manoeuvres.',
          'The landing gear folds into the airframe after takeoff.',
          'Navigation lights glow red on the left wing and green on the right. At night the landing light lights up the ground ahead.',
          'The details show best at Medium and High graphics quality. On Low the shape is the same but drawn more simply, which keeps the frame rate up on phones.',
          'Propeller aircraft still fly with their older models for now.',
        ],
      },
      {
        heading: 'Air bases',
        bullets: [
          'Arched hangars with open doors, T2 hangars, tent hangars, blister shelters and earth revetments.',
          'Your newest aircraft stand in hangars and shelters, the rest on the apron.',
          'At dusk the runway, taxiway, apron and hangar lights come on.',
          'Runway concrete, asphalt, corrugated sheet, canvas and pierced steel planking have more detail.',
        ],
      },
    ],
  },
  eposta: {
    title: 'Email for accounts: verification, account deletion, new feedback',
    summary: 'New accounts now need a verified email address. Existing accounts don’t have to add one. You can delete your account from Profile, and your feedback now reaches us directly by email.',
    cover: 'eposta-en.jpg',
    files: ['eposta-kod-en.jpg', 'eposta-profil-en.jpg'],
    captions: [
      'Just type the 6-digit code sent from warsimbox@gmail.com.',
      'Your email address, news permission, language and account deletion are all in Profile.',
    ],
    sections: [
      {
        heading: 'When you create an account',
        bullets: [
          'You need an email address, from any email service. It’s saved once you type the 6-digit code sent from warsimbox@gmail.com.',
          'You need to accept the Privacy Policy and the KVKK Privacy Notice. Both are also linked from the main menu.',
          'One email address can have one account. In Gmail, versions with dots or a “+tag” count as the same address.',
        ],
      },
      {
        heading: 'If you already have an account',
        bullets: [
          'You’re asked for an email address when the game opens or when you log in, but it isn’t required; your saves and scores stay where they are.',
          'If you close the window, you won’t be asked again for 7 days. You can add an address from Profile at any time.',
        ],
      },
      {
        heading: 'News emails are optional',
        bullets: [
          'News emails go only to players who allow them. You can allow them when you sign up, then turn them on or off in Profile.',
          'Your account language follows the language you pick in the game and is shown in Profile. Emails arrive in that language.',
        ],
      },
      {
        heading: 'Deleting your account',
        bullets: [
          'You can delete your account yourself from Profile with your password. Your saves, scores and email address are deleted too, and this can’t be undone.',
        ],
      },
      {
        heading: 'Feedback',
        bullets: [
          'Your thoughts and suggestions now land directly in our inbox. Sending them requires an account with an email address.',
          'The “I would pay … $ for this game on Steam” part is open to everyone: without an account, your commander name is enough; with one, you aren’t asked for a name.',
        ],
      },
    ],
  },
  gorunum: {
    title: 'New look, tidier hangar, easier typing on phones',
    summary: 'The interface is simpler and the hangar is split into generation tabs. On phones, the keyboard no longer covers the field you’re typing in. News now has an unread marker too.',
    cover: 'gorunum-en.jpg',
    files: ['gorunum-tel-en.jpg'],
    captions: [
      'The main menu on a short phone screen, with the unread count on News.',
    ],
    sections: [
      {
        heading: 'Interface',
        bullets: [
          'The selected item has a light background with a fading contrail under it.',
          'In-game top bars hang from the top of the screen, and window corners are cut like a swept wing.',
          'The market is simpler: flat rows instead of boxes inside boxes.',
          'Side panel close buttons sit right next to the panel.',
        ],
      },
      {
        heading: 'Hangar',
        bullets: [
          'Aircraft are split into generation tabs, and the list no longer runs off the screen.',
          'Future jets you couldn’t fly yet were removed from the list. Every aircraft you see in the hangar is in the game.',
        ],
      },
      {
        heading: 'Phones',
        bullets: [
          'The main menu and windows now fit on short screens and when the address bar is showing.',
          'When the keyboard opens, the window moves to the top of the screen so the field you’re typing in stays visible.',
          'The keyboard no longer opens by itself with the login window; it opens when you tap a text field.',
          'On 90–144 Hz screens the game draws about 60 frames per second, so your phone runs cooler.',
          'Automatic resolution drops sooner when the game starts to stutter. Graphics on phones were set to Low once; after that your choice is kept.',
        ],
      },
      {
        heading: 'Unread news',
        bullets: [
          'When you’re logged in, a number appears on News for new items and the list says “New”. The marker goes away when you open the item, on your other devices too.',
        ],
      },
    ],
  },
  ansiklopedi: {
    title: 'Aircraft encyclopedia, faster start, real ceilings',
    summary: 'The history and data of all 51 aircraft in the game are now in the encyclopedia. The game starts much faster on phones, and fighters climb to their real ceilings.',
    captions: [
      'Every aircraft page has its history, key facts, pictures of the in-game model and its figures in the game.',
    ],
    sections: [
      {
        text: [
          'Every aircraft in the game, from the 1937 Hurricane to Korean War jets, now has its own page: warsimbox.com/en/encyclopedia.',
        ],
      },
      {
        heading: 'Aircraft encyclopedia',
        bullets: [
          'Aircraft are listed from oldest to newest. Each page has the aircraft’s history, key facts (first flight, entry into service, designer, engine, guns…) and pictures of its in-game model.',
          'The In WarSimBox section: the aircraft’s top speed, climb, turn and stall speed in the game, and how to unlock it in research.',
          'An Encyclopedia button in the main menu; in the hangar, a “Read its history in the encyclopedia” link under the aircraft’s description.',
          'In English and Turkish.',
        ],
      },
      {
        heading: 'Faster start',
        bullets: [
          'The map is now prepared on several cores of your device at once: the game starts much faster and the loading screen no longer freezes.',
          'At start-up the Mainland map is prepared at the size you picked in the menu, so a new campaign there starts without waiting.',
          'Switching to another map or size takes less time too.',
        ],
      },
      {
        heading: 'Flight fixes',
        bullets: [
          'Fighters climb to their real service ceilings: how engine power falls off with altitude is tuned for each fighter.',
          'Each aircraft’s real top speed is its speed at the altitude where it is fastest: it does not exceed it at any altitude.',
          'In jets, drag rises steeply near the speed of sound as it did in reality; the F-86 and MiG-15 are fastest down low.',
        ],
      },
    ],
  },
  'yeni-adres': {
    title: 'New address warsimbox.com: password accounts, cloud saves, scores',
    summary: 'The game has its own address now. Accounts have passwords, saves live in the cloud, and the Scores tab ranks players weekly and all time.',
    sections: [
      {
        text: [
          'WarSimBox now lives at its own address: warsimbox.com. The old address (warsimbox.vercel.app) stays open for a while, then closes.',
        ],
      },
      {
        heading: 'If you played at the old address',
        bullets: [
          'Your saves are in that browser, and the new address cannot see them on its own. To move them, open the old address and press “Set password” in the main menu.',
          'Set a password for your account: the saves in that browser upload to the cloud.',
          'Then press “Log in” at warsimbox.com and use the same name and password. Your saves are in the Saves tab.',
          'If someone else has taken your name, pick another one; your saves still move over.',
        ],
      },
      {
        heading: 'Password accounts',
        bullets: [
          'Accounts have a name and a password. Someone who sees your name on the leaderboard can no longer get into your account.',
          'When you create an account you get a recovery code; write it down. If you forget your password, use Log in → Forgot password and this code to set a new one.',
          'If you lose the code too, write to us through Feedback or social media. Once a few questions confirm the account is yours, we send a new code.',
        ],
      },
      {
        heading: 'Cloud saves',
        bullets: [
          'Your saves are kept on the server: carry on from another phone or computer with the same account.',
          'Without a connection a save is written to your device first (“on this device” tag) and uploads by itself once you are back online.',
        ],
      },
      {
        heading: 'Scores and profile',
        bullets: [
          'The Scores tab in the main menu: Kills, Wins, Earned, biggest Air force and play Time. All time and this week.',
          'Only campaigns played with an account count; scenarios and guest games do not. Time is real time: it stops when the game is open but you are away.',
          'Profile: tap your name at the top right (in a campaign, ☰ Menu → Profile and scores). Your scores, your rank and password change are there.',
        ],
      },
    ],
  },
  'yeni-gorunum': {
    title: 'A new look: sky, clouds and sunsets',
    summary: 'A day cycle, clouds, a rolling sea and contrails; aircraft in their real paint schemes and rebuilt structures.',
    captions: [
      'B-17s at 8.6 km at sunset: contrails behind the engines of high-flying aircraft.',
      'Clouds drift with the wind and cast shadows on the ground.',
      'A rolling sea that reflects the sky, with the sun’s glitter path.',
      'A P-51D in its real paint: canopy reflections, exhausts, a spinning propeller disc.',
      'A night raid: lit factory windows and tracers in the sky.',
      'Smoke columns rising from bombed buildings, bent by the wind.',
    ],
    sections: [
      {
        text: [
          'WarSimBox has a whole new look. The simple low-poly style stays; light, sky, water and detail are much richer.',
        ],
      },
      {
        heading: 'Sky and weather',
        bullets: [
          'Sky, sun and haze that thins with height: light mist in the valleys, clear air up high; the map is visible all the way to the horizon.',
          'Day cycle: one game day lasts 48 minutes. Sunrise, golden hour, sunset and a starry, moonlit night.',
          'Clouds: cumulus and stratocumulus down low, cirrus up high. They drift with the wind, cast shadows and glow at sunset. They fade out in the strategy view so the map stays readable.',
          'Sea: waves, water that reflects the sky, the glitter path of the sun (the moon at night) and foam along the shore.',
        ],
      },
      {
        heading: 'Aircraft',
        bullets: [
          'Every aircraft wears its real factory paint: camouflage patterns and national markings. Only those that were really unpainted (P-51D, B-17G, MiG-15…) are bare metal.',
          'Wood, fabric and metal surfaces, panel lines, rivets and exhaust stains; canopy reflections, a pilot, the aerial wire and a spinning propeller disc.',
          'Team colours are gone: tell friend from foe by the label colour, and in the distant view by the team-coloured arrows.',
          'Engines flying high (above 6.8 km) leave contrails, which glow orange and pink at sunset. The AI sees them too: an aircraft trailing a contrail is spotted from far away.',
        ],
      },
      {
        heading: 'Smoke, fire and buildings',
        bullets: [
          'Soft smoke and fireballs that cool to embers. Bomb smoke rises like a mushroom, and burning buildings send up black columns bent by the wind.',
          'Buildings rebuilt: brick, plaster, concrete and corrugated iron; sawtooth-roofed factories, airbases with hangars and a control tower, sandbagged flak positions and a Freya radar. Windows light up at night, and bombed buildings turn dark.',
          'Field strips, forest patches and rock layers on the terrain.',
        ],
      },
      {
        heading: 'Graphics settings',
        bullets: [
          'Settings → Graphics → Quality: Low, Medium or High. The default is Low, so phones run smoothly.',
          'Clouds, the rolling sea and the fine aircraft details appear on Medium and High. If your device is powerful, try High.',
          'The day cycle and the clouds can each be turned off (with the day cycle off it is always daytime).',
        ],
      },
    ],
  },
  ogretici: {
    title: 'Tutorial: learn the game step by step',
    summary: 'A short tutorial for new players: we plan your first mission together.',
    captions: ['It asks when you press “Start game”: start the tutorial, close it, or don’t ask again.'],
    sections: [
      {
        text: [
          'New players were finding the game confusing, so there is now a short tutorial. It asks when you press “Start game” and takes about 5 minutes.',
        ],
      },
      {
        heading: 'Five parts',
        bullets: [
          'Main menu: language, map and map size, account, news, social media and feedback.',
          'Map: panning, zooming and rotating the camera, and speeding up time.',
          'First mission: select your base, check your hangar, plan and launch your first combat air patrol together, and follow your flight.',
          'Grow your country: treasury, building, the factory and research.',
          'War: enemy targets, the alert flight and how to win.',
        ],
      },
      {
        heading: 'How it works',
        bullets: [
          'Everything except the part being shown is dimmed, and only that part can be tapped. The game pauses while you read.',
          'Skip a part with “Next part ›”, or leave with “End tutorial”.',
          'If you tick “Don’t ask again”, it is saved to your account when you are logged in, otherwise in this browser.',
          'You can also start it from inside a campaign: ☰ Menu → Tutorial.',
        ],
      },
      {
        heading: 'Also',
        bullets: [
          'Follow us: Instagram, YouTube and TikTok links are in the main menu and at the top of the News; that is where we post new videos.',
        ],
      },
    ],
  },
  'harita-buyuklugu': {
    title: 'Faster wars: map size and 2× on the open road',
    summary: 'Pick a Small 150, Medium 200 or Large 300 km map; while your flights are on the road, the game runs at 2× by itself.',
    captions: ['While a flight is on the road, the 1× button turns warm and reads “2×”.'],
    sections: [
      {
        text: [
          'On the big map, aircraft took a long time to reach their targets, and speeding the game up spoiled the fighting. Here are two fixes.',
        ],
      },
      {
        heading: 'Map size',
        bullets: [
          'In the main menu, below the map: Small 150 km, Medium 200 km (default), Large 300 km. The distance to the nearest enemy base is shown next to it.',
          'On the small map the bases are close together and the war starts quickly; on the large one, flights take longer.',
          'The terrain has the same shape at every size; runways, towns and close-up detail stay at real scale.',
          'Older saves open on the 300 km map.',
        ],
      },
      {
        heading: 'Automatic 2× on the open road',
        bullets: [
          'At 1×, if your flights are only on the road (forming up, heading to the target or returning), the game runs at 2× by itself; the 1× button turns warm and reads “2×”.',
          'It drops back to 1× at once when a mission starts (patrol, bombing, ground attack, interception), in combat, for take-off and landing, or when a known enemy comes near your flights or buildings.',
          'If you pick another speed, it is left alone. Turn it off in Settings → Game → “Automatic 2× on the open road”.',
        ],
      },
    ],
  },
  ingilizce: {
    title: 'Now in English',
    summary: 'Switch the whole game between English and Turkish with one tap on the EN | TR button in the main menu.',
    captions: ['The EN | TR button at the top right of the main menu: the dark side shows the current language.'],
    sections: [
      {
        text: [
          'WarSimBox can now be played in English. Tap the EN | TR button at the top right of the main menu once: the dark side slides across, a small plane towing a banner flies past, and the game opens in the new language.',
        ],
      },
      {
        heading: 'What is translated',
        bullets: [
          'Menus, panels, the mission planner, the research tree, the market, building and settings.',
          'Aircraft descriptions, hangar data, scenarios, maps and the news.',
          'The event log and the lines that tell you what each aircraft is doing (“Defensive: break turn” and so on).',
          'Numbers and units follow the language: 40%, 7.7 mm and 25,000 kr in English.',
        ],
      },
      {
        heading: 'Good to know',
        bullets: [
          'On first launch the game uses your browser\'s language; your choice is remembered on this device.',
          'The language can only be changed from the main menu. To switch during a game, save first, then return to the main menu.',
          'In older saves, building names and past events stay in the language they were saved in; a new campaign starts in the language you chose.',
        ],
      },
      {
        heading: 'Also',
        bullets: ['On laptop screens (1280–1600 px) the top bar no longer overflows and button labels no longer break onto two lines.'],
      },
    ],
  },
  sesler: {
    title: 'Sounds are here',
    summary: 'Real recordings: warplane engines, machine guns and cannon, flak, explosions and an air raid siren.',
    sections: [
      {
        text: [
          'WarSimBox now has sound, and every sound is a real recording: warplanes at air shows, firing ranges, artillery and a real air raid siren. Zoom in and you are in the middle of the fight; zoom out and the battle sounds distant, muffled and echoing, and the map goes quiet in the strategy view. Important events are heard wherever the camera is.',
        ],
      },
      {
        heading: 'Aircraft',
        bullets: [
          'Inline engines sound like the Bf 109E\'s Daimler-Benz DB 601, radials like the Fw 190A\'s BMW 801, multi-engine types like a four-engine piston aircraft, and jets like the J79 turbojet; revs follow the throttle and the pitch shifts with Doppler.',
          'When an aircraft passes close by, a real flyby recording for its type plays: Spitfire, Bf 109, P-47, Fw 190, Lancaster, jet.',
          'The Ju 87 B\'s siren wails as it dives, rising in pitch as it speeds up.',
        ],
      },
      {
        heading: 'Guns and explosions',
        bullets: [
          'Guns sound by calibre and number of barrels: rifle-calibre machine guns from a WWII Maxim, 12.7 mm from .50 BMG shots, 20 mm from a Lahti L-39; shots line up at the real rate of fire and the echo follows the end of a burst.',
          'Flak has the 37–40 mm "pom-pom" and the heavy 88–128 mm guns, with shrapnel bursting in the air.',
          'Near and distant bomb explosions sound different; a distant explosion is heard a little after its flash.',
        ],
      },
      {
        heading: 'Alerts',
        bullets: [
          'An air raid siren sounds when enemy aircraft approach your territory, and a hand-cranked fire bell when one of your buildings is hit.',
          'Research reports arrive with a typewriter bell and mission reports in Morse over the radio; victory brings a cavalry charge bugle, defeat "Taps".',
        ],
      },
      {
        heading: 'Settings',
        bullets: [
          'The speaker at the top right (or the N key) mutes and unmutes the sound.',
          'Settings → Sound: master, battle sounds, alerts and interface each have their own volume.',
          'No sound on your phone? Check the phone\'s silent switch.',
        ],
      },
      {
        heading: 'Sound recordings',
        text: ['The recordings come from Freesound.org; all are open for commercial use (CC0 or CC BY). Thanks to the recordists:'],
        links: SOUND_CREDITS.map((c) => ({ text: `${c.title.replace(/\.(wav|mp3|flac|aif|ogg)$/i, '')} — ${c.user} (${c.license})`, href: c.url })),
      },
    ],
  },
  'telefonda-oyna': {
    title: 'Play on your phone',
    summary: 'A layout for phones in landscape, touch camera controls, news and feedback.',
    sections: [
      {
        text: [
          'WarSimBox now plays on phones too. Turn your phone sideways: the top bar switches to a compact layout, the side panels start closed and the right panel opens when you select something.',
        ],
      },
      {
        heading: 'Touch',
        bullets: [
          'One finger pans the map; two fingers zoom, rotate when you twist them, and tilt when you slide them up or down together.',
          'Tap: select · double tap: follow an aircraft · long press: cancel.',
          'When building, a tap shows where the building will go; place it with the “Rotate”, “Place” and “Cancel” buttons at the bottom.',
          'Choose “Add to Home Screen” in your browser and the game opens without browser bars.',
        ],
      },
      {
        heading: 'New in the main menu',
        bullets: [
          'News at the top left: update notes and pictures.',
          'Feedback on the right: write what you think and fill in “I would pay … $ for this game on Steam”; no account needed.',
          'On a computer the game goes fullscreen when it starts; the ⛶ button toggles fullscreen.',
        ],
      },
    ],
  },
  'son-kalan-kazanir': {
    title: 'Last one standing wins',
    summary: 'The campaign now has an end: elimination, victory and repairs.',
    captions: ['Just select the damaged building and press “Repair”.'],
    sections: [
      {
        text: [
          'The campaign now ends when only one nation is left on the map. A nation that loses all its airbases has 5 minutes to start building a new one; if it cannot, it is eliminated, its remaining buildings are abandoned and its aircraft in the air land in neutral countries.',
          'When your last airbase falls, a countdown appears at the top of the screen. When you are eliminated or win, a campaign summary opens; you can stay on the map and keep watching if you like.',
        ],
      },
      {
        heading: 'Repairs',
        text: [
          'Damaged buildings can now be repaired. Select one and press “Repair”: repairs are slow and paid for step by step. A building that is hit waits 10 minutes before repairs resume; damage between raids is undone, but a siege in progress is not wiped away.',
        ],
      },
      {
        heading: 'A faster game',
        bullets: [
          'Aircraft, buildings, base facilities, flak and research all cost 30% less.',
          'Airbase strength went down from 3,000 to 1,600; a single bomb still cannot destroy one.',
          'Destroying a main base takes about half as long as in the previous version.',
        ],
      },
    ],
  },
  'rakip-komutanlar': {
    title: 'Smarter rival commanders',
    summary: 'Bots now budget, expand and attack according to a plan.',
    captions: ['Over time, bots build their second and third airbases.'],
    sections: [
      {
        text: [
          'Rival nations now split their money: one share for new mines and bases, one for the air force and defences, the rest for research. They used to stop research and production altogether while saving up for mines.',
        ],
      },
      {
        heading: 'Defence and placement',
        bullets: [
          'Flak batteries are placed right next to what they protect: the runway, the factory and the mines.',
          'Batteries can now be built just outside an airbase\'s fence; that goes for you too.',
          'Mines and radars are built on the side facing away from the enemy.',
        ],
      },
      {
        heading: 'Expansion',
        text: [
          'Over time, bots build second and third airbases, add factories to the new bases and spread their aircraft across them. A bot whose main base falls fights on from its other bases.',
        ],
      },
      {
        heading: 'Plan of attack',
        text: [
          'Each bot picks a target nation: first it strikes the surroundings (flak, radar, factory, mines), then it goes for the main base. Bots try not to all gang up on the same nation.',
          'Alert interceptors take off at least in pairs, in fours against a big formation; they go for bombers first and do not chase enemies far beyond the defended zone.',
        ],
      },
    ],
  },
  'ucaksavar-dalas': {
    title: 'Flak and dogfight AI',
    summary: 'Realistic flak, evasive manoeuvres and smarter fighters.',
    captions: ['A low-level dogfight: Spitfires and a Bf 109 F breaking up in mid-air.'],
    sections: [
      {
        heading: 'Flak',
        bullets: [
          'Guns are limited by how fast they can traverse: heavy guns cannot follow an aircraft passing low and fast.',
          'Heavy guns fire at where the target is going; rangefinder, predictor and radar research improve accuracy.',
          'Aircraft avoid flak zones and change heading and altitude under fire.',
        ],
      },
      {
        heading: 'Fighters',
        bullets: [
          'Fighters attack a defended bomber box from the front instead of crawling up from behind.',
          'Fast fighters escape a better-turning opponent down low by weaving to open the speed gap, not by turning.',
          'Escorts fly S-turns beside the flight they protect to keep their speed up.',
        ],
      },
      {
        heading: 'Gunners',
        text: ['Bomber gunners fire with realistic accuracy; powered turrets track better than hand-held guns.'],
      },
    ],
  },
  'gorev-dagilimi': {
    title: 'Task split in the mission planner',
    summary: 'Split your flights in two and see the odds based on your load.',
    sections: [
      {
        text: [
          'You can split one aircraft type between two jobs: on patrol, some go for escort fighters and some for bombers; in dive bombing and ground attack, some first suppress the flak around the target.',
        ],
      },
      {
        bullets: [
          'The success estimate works out whether your load is enough to destroy the target (“Expected damage ≈21%, needed 12%”).',
          'If the flight a close escort protects goes down, it switches to protecting another flight in the package.',
          'The Active missions panel shows each flight\'s task.',
        ],
      },
    ],
  },
  'yeni-ucaklar': {
    title: 'Mission results and 16 new aircraft',
    summary: 'Missions end in success, failure or no result; rewards only for success.',
    sections: [
      {
        text: [
          'Every mission now ends according to what actually happened in the air. Rewards are paid only for successful missions; the planner shows an estimated chance of success. Research raises the odds, but no mission is ever certain.',
        ],
      },
      {
        heading: 'New aircraft',
        text: [
          'The I-16, A6M2 Zero, Blenheim, P-40E, Pe-2, Yak-3, La-7, P-38J, F6F-5 Hellcat, Lancaster, Mosquito, He 162, F-80C, Vampire, Ar 234 and Il-28 joined the research tree.',
        ],
      },
    ],
  },
  'yeni-haritalar': {
    title: 'Two new 300 km maps',
    summary: 'Mainland and Archipelago: battlefields four times larger.',
    sections: [
      {
        text: [
          'The maps grew to 300 × 300 km. Mainland is a wide country split by mountains and a gulf; Archipelago is six islands and a neutral volcanic island in the middle. Pick your map and the number of enemies (1–5) in the main menu.',
        ],
      },
      {
        bullets: [
          'Dive bombing aim was fixed: most bombs now land within 60 m of the target.',
          'High-flying jet bombers release their bombs at the right distance.',
        ],
      },
    ],
  },
  'ana-menu': {
    title: 'Main menu, accounts and saves',
    summary: 'Log in with your name, save your game and continue where you left off.',
    sections: [
      {
        text: [
          'The game now opens with a main menu, while rival nations fight each other in the background. Log in at the top right with just a name; come back with the same name and your saves are waiting.',
        ],
      },
      {
        bullets: [
          'Esc opens the pause menu: resume, save, saves and display settings.',
          'While the game runs, it autosaves every 5 minutes.',
          'Guest games are not saved.',
        ],
      },
    ],
  },
  ekonomi: {
    title: 'Economy: money, mines and the market',
    summary: 'Everything has a price; income comes from mines and from the war.',
    sections: [
      {
        text: [
          'Building aircraft, putting up buildings and doing research all cost money. Income comes from four places: mines, enemy aircraft shot down, enemy buildings destroyed and aircraft sold to neutral countries.',
        ],
      },
      {
        bullets: [
          'Mine yield varies a lot from place to place and is not shown on the map; you only find out by building.',
          'Sweden, Switzerland, Spain, Portugal, Argentina and Türkiye sell aircraft on the market.',
          'The treasury chip in the top bar shows your balance and ledger.',
        ],
      },
    ],
  },
  'gercek-ucaklar': {
    title: 'Real aircraft, real physics',
    summary: 'Aircraft that fly by real data, with a detailed damage model.',
    sections: [
      {
        text: [
          'Every aircraft is defined by its real mass, wing area, engine power and weapons; the atmosphere, Mach effects, propeller and jet thrust are all calculated.',
        ],
      },
      {
        bullets: [
          'Component damage: engines, fuel, controls, fire and explosions.',
          'The crew of a falling aircraft can bail out; those who land in friendly territory return.',
          'Free loadouts: bombs, rockets or fuel tanks per hardpoint.',
        ],
      },
    ],
  },
};
