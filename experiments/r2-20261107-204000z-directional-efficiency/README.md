# Directional-efficiency inventory controller on the remote runner

<!-- experiment-catalog:begin -->
## Aktuální stav a uložené běhy

Tuto část vytváří `python experiment.py catalog --write`. Stav se sem ručně nepíše.

Kdo / model / reasoning effort: Padi142 · gpt-6.1-sol · high.

Tento pokus není řízený kampaní. Závěr a případné ruční důkazy jsou v textu reportu.

| Běh | Kandidát | Kdo / model / effort | Data / část | Stav | PnL | Vzorkovaný propad | Pokuta |
| --- | --- | --- | --- | --- | ---: | ---: | ---: |
| [20261107T204346072272Z-dbaaee08fe56](../runs/20261107T204346072272Z-dbaaee08fe56/outcome.json) | r2-20261107-204000z-directional-efficiency-accounting | Padi142 · gpt-6.1-sol · high | 88ff641e / train / walk-forward | Dokončeno | 26399 | 4802 | 0 |
| [20261107T204346151906Z-00f752766556](../runs/20261107T204346151906Z-00f752766556/outcome.json) | r2-20261107-204000z-directional-efficiency-original | Padi142 · gpt-6.1-sol · high | 88ff641e / train / walk-forward | Dokončeno | 9994.64 | 45488 | 1009.36 |
| [20261107T204346166652Z-d36510b61529](../runs/20261107T204346166652Z-d36510b61529/outcome.json) | r2-20261107-204000z-directional-efficiency-reference | Padi142 · gpt-6.1-sol · high | 88ff641e / train / walk-forward | Dokončeno | 27174 | 10738 | 100 |
| [20261107T204346218864Z-474870a24068](../runs/20261107T204346218864Z-474870a24068/outcome.json) | r2-20261107-204000z-directional-efficiency-parity | Padi142 · gpt-6.1-sol · high | 88ff641e / train / walk-forward | Dokončeno | 29032 | 3170 | 538.97 |
| [20261107T204346238026Z-311f41cb55da](../runs/20261107T204346238026Z-311f41cb55da/outcome.json) | r2-20261107-204000z-directional-efficiency-ioc-all | Padi142 · gpt-6.1-sol · high | 88ff641e / train / walk-forward | Dokončeno | 29032 | 3170 | 538.97 |
| [20261107T204455791243Z-e99dd747ce2d](../runs/20261107T204455791243Z-e99dd747ce2d/outcome.json) | r2-20261107-204000z-directional-efficiency-dir-w1-m1-e20-f0 | Padi142 · gpt-6.1-sol · high | 88ff641e / train / walk-forward | Dokončeno | 22163 | 2978 | 0 |
| [20261107T204455816237Z-c5f99959558b](../runs/20261107T204455816237Z-c5f99959558b/outcome.json) | r2-20261107-204000z-directional-efficiency-dir-w1-m2-e50-f25 | Padi142 · gpt-6.1-sol · high | 88ff641e / train / walk-forward | Dokončeno | 24611 | 4857 | 0 |
| [20261107T204455847908Z-c797a286d31c](../runs/20261107T204455847908Z-c797a286d31c/outcome.json) | r2-20261107-204000z-directional-efficiency-dir-w1-m1-e20-f50 | Padi142 · gpt-6.1-sol · high | 88ff641e / train / walk-forward | Dokončeno | 23781 | 3700 | 0 |
| [20261107T204455851052Z-c51dc6883475](../runs/20261107T204455851052Z-c51dc6883475/outcome.json) | r2-20261107-204000z-directional-efficiency-dir-w1-m2-e50-f50 | Padi142 · gpt-6.1-sol · high | 88ff641e / train / walk-forward | Dokončeno | 25006 | 4894 | 0 |
| [20261107T204455859567Z-b4e5cf2043d9](../runs/20261107T204455859567Z-b4e5cf2043d9/outcome.json) | r2-20261107-204000z-directional-efficiency-dir-w1-m2-e20-f0 | Padi142 · gpt-6.1-sol · high | 88ff641e / train / walk-forward | Dokončeno | 25371 | 4535 | 0 |
| [20261107T204455869825Z-b9cc0493ffcb](../runs/20261107T204455869825Z-b9cc0493ffcb/outcome.json) | r2-20261107-204000z-directional-efficiency-dir-w1-m1-e50-f50 | Padi142 · gpt-6.1-sol · high | 88ff641e / train / walk-forward | Dokončeno | 22665 | 4455 | 0 |
| [20261107T204455871918Z-5137bf29c85e](../runs/20261107T204455871918Z-5137bf29c85e/outcome.json) | r2-20261107-204000z-directional-efficiency-dir-w1-m2-e20-f50 | Padi142 · gpt-6.1-sol · high | 88ff641e / train / walk-forward | Dokončeno | 25563 | 4893 | 0 |
| [20261107T204455904948Z-134ec47ac788](../runs/20261107T204455904948Z-134ec47ac788/outcome.json) | r2-20261107-204000z-directional-efficiency-dir-w1-m4-e20-f25 | Padi142 · gpt-6.1-sol · high | 88ff641e / train / walk-forward | Dokončeno | 26451 | 4669 | 0 |
| [20261107T204455926685Z-6583dd2a7b86](../runs/20261107T204455926685Z-6583dd2a7b86/outcome.json) | r2-20261107-204000z-directional-efficiency-dir-w1-m4-e50-f0 | Padi142 · gpt-6.1-sol · high | 88ff641e / train / walk-forward | Dokončeno | 26539 | 4576 | 0 |
| [20261107T204455935143Z-31b66dc16ec6](../runs/20261107T204455935143Z-31b66dc16ec6/outcome.json) | r2-20261107-204000z-directional-efficiency-dir-w1-m1-e50-f25 | Padi142 · gpt-6.1-sol · high | 88ff641e / train / walk-forward | Dokončeno | 22218 | 4259 | 0 |
| [20261107T204455941324Z-50148afc74e2](../runs/20261107T204455941324Z-50148afc74e2/outcome.json) | r2-20261107-204000z-directional-efficiency-dir-w1-m1-e20-f25 | Padi142 · gpt-6.1-sol · high | 88ff641e / train / walk-forward | Dokončeno | 23293 | 3549 | 0 |
| [20261107T204455950474Z-889605baa6b6](../runs/20261107T204455950474Z-889605baa6b6/outcome.json) | r2-20261107-204000z-directional-efficiency-dir-w1-m2-e20-f25 | Padi142 · gpt-6.1-sol · high | 88ff641e / train / walk-forward | Dokončeno | 25406 | 4723 | 0 |
| [20261107T204455963488Z-44c81977e6b3](../runs/20261107T204455963488Z-44c81977e6b3/outcome.json) | r2-20261107-204000z-directional-efficiency-dir-w1-m4-e20-f50 | Padi142 · gpt-6.1-sol · high | 88ff641e / train / walk-forward | Dokončeno | 26390 | 4617 | 0 |
| [20261107T204456777728Z-f21061d5060f](../runs/20261107T204456777728Z-f21061d5060f/outcome.json) | r2-20261107-204000z-directional-efficiency-dir-w1-m2-e50-f0 | Padi142 · gpt-6.1-sol · high | 88ff641e / train / walk-forward | Dokončeno | 24981 | 4745 | 0 |
| [20261107T204456779993Z-bbceea7d9e3c](../runs/20261107T204456779993Z-bbceea7d9e3c/outcome.json) | r2-20261107-204000z-directional-efficiency-dir-w3-m1-e20-f50 | Padi142 · gpt-6.1-sol · high | 88ff641e / train / walk-forward | Dokončeno | 22937 | 4214 | 0 |
| [20261107T204456781758Z-d0bc5d215519](../runs/20261107T204456781758Z-d0bc5d215519/outcome.json) | r2-20261107-204000z-directional-efficiency-dir-w1-m4-e50-f25 | Padi142 · gpt-6.1-sol · high | 88ff641e / train / walk-forward | Dokončeno | 26018 | 4753 | 0 |
| [20261107T204456782996Z-cebd49f1456f](../runs/20261107T204456782996Z-cebd49f1456f/outcome.json) | r2-20261107-204000z-directional-efficiency-dir-w3-m1-e50-f50 | Padi142 · gpt-6.1-sol · high | 88ff641e / train / walk-forward | Dokončeno | 22149 | 5117 | 0 |
| [20261107T204456787885Z-8720cebf0199](../runs/20261107T204456787885Z-8720cebf0199/outcome.json) | r2-20261107-204000z-directional-efficiency-dir-w3-m1-e20-f25 | Padi142 · gpt-6.1-sol · high | 88ff641e / train / walk-forward | Dokončeno | 22198 | 4252 | 0 |
| [20261107T204456813657Z-d60920c6018d](../runs/20261107T204456813657Z-d60920c6018d/outcome.json) | r2-20261107-204000z-directional-efficiency-dir-w1-m4-e20-f0 | Padi142 · gpt-6.1-sol · high | 88ff641e / train / walk-forward | Dokončeno | 26995 | 4530 | 0 |
| [20261107T204456952555Z-456b8762559b](../runs/20261107T204456952555Z-456b8762559b/outcome.json) | r2-20261107-204000z-directional-efficiency-dir-w3-m1-e50-f25 | Padi142 · gpt-6.1-sol · high | 88ff641e / train / walk-forward | Dokončeno | 20360 | 5201 | 0 |
| [20261107T204457080078Z-654668b6ed57](../runs/20261107T204457080078Z-654668b6ed57/outcome.json) | r2-20261107-204000z-directional-efficiency-dir-w1-m4-e50-f50 | Padi142 · gpt-6.1-sol · high | 88ff641e / train / walk-forward | Dokončeno | 26070 | 4726 | 0 |
| [20261107T204457157614Z-9f0203252cf4](../runs/20261107T204457157614Z-9f0203252cf4/outcome.json) | r2-20261107-204000z-directional-efficiency-dir-w3-m1-e20-f0 | Padi142 · gpt-6.1-sol · high | 88ff641e / train / walk-forward | Dokončeno | 19789 | 4330 | 0 |
| [20261107T204527306014Z-3d72ed348ba0](../runs/20261107T204527306014Z-3d72ed348ba0/outcome.json) | r2-20261107-204000z-directional-efficiency-dir-w3-m2-e50-f25 | Padi142 · gpt-6.1-sol · high | 88ff641e / train / walk-forward | Dokončeno | 22898 | 5240 | 0 |
| [20261107T204527306986Z-7b81f7365aee](../runs/20261107T204527306986Z-7b81f7365aee/outcome.json) | r2-20261107-204000z-directional-efficiency-dir-w3-m2-e20-f50 | Padi142 · gpt-6.1-sol · high | 88ff641e / train / walk-forward | Dokončeno | 25942 | 4303 | 0 |
| [20261107T204527307585Z-423833624a75](../runs/20261107T204527307585Z-423833624a75/outcome.json) | r2-20261107-204000z-directional-efficiency-dir-w3-m2-e20-f25 | Padi142 · gpt-6.1-sol · high | 88ff641e / train / walk-forward | Dokončeno | 26232 | 4252 | 0 |
| [20261107T204527308992Z-5c74159178f2](../runs/20261107T204527308992Z-5c74159178f2/outcome.json) | r2-20261107-204000z-directional-efficiency-dir-w3-m4-e20-f0 | Padi142 · gpt-6.1-sol · high | 88ff641e / train / walk-forward | Dokončeno | 29242 | 4451 | 0 |
| [20261107T204527309901Z-c4430afe02d9](../runs/20261107T204527309901Z-c4430afe02d9/outcome.json) | r2-20261107-204000z-directional-efficiency-dir-w3-m2-e20-f0 | Padi142 · gpt-6.1-sol · high | 88ff641e / train / walk-forward | Dokončeno | 25865 | 4330 | 0 |
| [20261107T204527310715Z-0e32f6938cff](../runs/20261107T204527310715Z-0e32f6938cff/outcome.json) | r2-20261107-204000z-directional-efficiency-dir-w3-m2-e50-f50 | Padi142 · gpt-6.1-sol · high | 88ff641e / train / walk-forward | Dokončeno | 23791 | 5156 | 0 |
| [20261107T204527314919Z-42d7686c8ce9](../runs/20261107T204527314919Z-42d7686c8ce9/outcome.json) | r2-20261107-204000z-directional-efficiency-dir-w3-m4-e50-f0 | Padi142 · gpt-6.1-sol · high | 88ff641e / train / walk-forward | Dokončeno | 26173 | 5279 | 0 |
| [20261107T204527337692Z-2ad98ffe41f7](../runs/20261107T204527337692Z-2ad98ffe41f7/outcome.json) | r2-20261107-204000z-directional-efficiency-dir-w3-m4-e20-f25 | Padi142 · gpt-6.1-sol · high | 88ff641e / train / walk-forward | Dokončeno | 28401 | 4344 | 0 |
| [20261107T204527375261Z-1bdf97bfe88c](../runs/20261107T204527375261Z-1bdf97bfe88c/outcome.json) | r2-20261107-204000z-directional-efficiency-dir-w3-m2-e50-f0 | Padi142 · gpt-6.1-sol · high | 88ff641e / train / walk-forward | Dokončeno | 21814 | 5223 | 0 |
| [20261107T204527395460Z-ab456e3fc34e](../runs/20261107T204527395460Z-ab456e3fc34e/outcome.json) | r2-20261107-204000z-directional-efficiency-dir-w3-m1-e50-f0 | Padi142 · gpt-6.1-sol · high | 88ff641e / train / walk-forward | Dokončeno | 18141 | 5184 | 0 |
| [20261107T204527400921Z-0320aa6897e2](../runs/20261107T204527400921Z-0320aa6897e2/outcome.json) | r2-20261107-204000z-directional-efficiency-dir-w3-m4-e50-f25 | Padi142 · gpt-6.1-sol · high | 88ff641e / train / walk-forward | Dokončeno | 25757 | 5260 | 0 |
| [20261107T204527443960Z-7998607151db](../runs/20261107T204527443960Z-7998607151db/outcome.json) | r2-20261107-204000z-directional-efficiency-dir-w10-m1-e20-f0 | Padi142 · gpt-6.1-sol · high | 88ff641e / train / walk-forward | Dokončeno | 24529 | 3657 | 0 |
| [20261107T204527454784Z-07b56db45448](../runs/20261107T204527454784Z-07b56db45448/outcome.json) | r2-20261107-204000z-directional-efficiency-dir-w3-m4-e50-f50 | Padi142 · gpt-6.1-sol · high | 88ff641e / train / walk-forward | Dokončeno | 26047 | 5176 | 0 |
| [20261107T204527456604Z-e4c3d96e67bd](../runs/20261107T204527456604Z-e4c3d96e67bd/outcome.json) | r2-20261107-204000z-directional-efficiency-dir-w1-m1-e50-f0 | Padi142 · gpt-6.1-sol · high | 88ff641e / train / walk-forward | Dokončeno | 21159 | 4146 | 0 |
| [20261107T204527569725Z-003fa07dab5a](../runs/20261107T204527569725Z-003fa07dab5a/outcome.json) | r2-20261107-204000z-directional-efficiency-dir-w3-m4-e20-f50 | Padi142 · gpt-6.1-sol · high | 88ff641e / train / walk-forward | Dokončeno | 28043 | 4399 | 0 |
| [20261107T204528034288Z-5672eef386a1](../runs/20261107T204528034288Z-5672eef386a1/outcome.json) | r2-20261107-204000z-directional-efficiency-dir-w10-m1-e20-f50 | Padi142 · gpt-6.1-sol · high | 88ff641e / train / walk-forward | Dokončeno | 25542 | 3996 | 0 |
| [20261107T204528036561Z-d040ac366b7b](../runs/20261107T204528036561Z-d040ac366b7b/outcome.json) | r2-20261107-204000z-directional-efficiency-dir-w10-m1-e50-f0 | Padi142 · gpt-6.1-sol · high | 88ff641e / train / walk-forward | Dokončeno | 23581 | 4896 | 0 |
| [20261107T204528049229Z-a91155641de3](../runs/20261107T204528049229Z-a91155641de3/outcome.json) | r2-20261107-204000z-directional-efficiency-dir-w10-m1-e20-f25 | Padi142 · gpt-6.1-sol · high | 88ff641e / train / walk-forward | Dokončeno | 25451 | 3799 | 0 |
| [20261107T204528055689Z-babc5fa6df20](../runs/20261107T204528055689Z-babc5fa6df20/outcome.json) | r2-20261107-204000z-directional-efficiency-dir-w10-m1-e50-f25 | Padi142 · gpt-6.1-sol · high | 88ff641e / train / walk-forward | Dokončeno | 24366 | 4872 | 0 |
| [20261107T204528068357Z-d08f5fe87268](../runs/20261107T204528068357Z-d08f5fe87268/outcome.json) | r2-20261107-204000z-directional-efficiency-dir-w10-m2-e20-f50 | Padi142 · gpt-6.1-sol · high | 88ff641e / train / walk-forward | Dokončeno | 24734 | 3996 | 0 |
| [20261107T204528078441Z-700815f6e261](../runs/20261107T204528078441Z-700815f6e261/outcome.json) | r2-20261107-204000z-directional-efficiency-dir-w10-m2-e50-f0 | Padi142 · gpt-6.1-sol · high | 88ff641e / train / walk-forward | Dokončeno | 23581 | 4896 | 0 |
| [20261107T204528084257Z-b52b5e3a8322](../runs/20261107T204528084257Z-b52b5e3a8322/outcome.json) | r2-20261107-204000z-directional-efficiency-dir-w10-m2-e20-f0 | Padi142 · gpt-6.1-sol · high | 88ff641e / train / walk-forward | Dokončeno | 22810 | 3657 | 0 |
| [20261107T204528172406Z-83103a3c4a16](../runs/20261107T204528172406Z-83103a3c4a16/outcome.json) | r2-20261107-204000z-directional-efficiency-dir-w10-m2-e20-f25 | Padi142 · gpt-6.1-sol · high | 88ff641e / train / walk-forward | Dokončeno | 24219 | 3799 | 0 |
| [20261107T204528246697Z-dd55a7d6349f](../runs/20261107T204528246697Z-dd55a7d6349f/outcome.json) | r2-20261107-204000z-directional-efficiency-dir-w10-m1-e50-f50 | Padi142 · gpt-6.1-sol · high | 88ff641e / train / walk-forward | Dokončeno | 25101 | 4846 | 0 |
| [20261107T204558407712Z-6777d5721d0f](../runs/20261107T204558407712Z-6777d5721d0f/outcome.json) | r2-20261107-204000z-directional-efficiency-dir-w10-m4-e20-f50 | Padi142 · gpt-6.1-sol · high | 88ff641e / train / walk-forward | Dokončeno | 26472 | 4071 | 0 |
| [20261107T204558429039Z-925dfb026f03](../runs/20261107T204558429039Z-925dfb026f03/outcome.json) | r2-20261107-204000z-directional-efficiency-dir-w10-m4-e50-f25 | Padi142 · gpt-6.1-sol · high | 88ff641e / train / walk-forward | Dokončeno | 24542 | 4872 | 0 |
| [20261107T204558436340Z-2748ef2c0aba](../runs/20261107T204558436340Z-2748ef2c0aba/outcome.json) | r2-20261107-204000z-directional-efficiency-dir-w10-m2-e50-f25 | Padi142 · gpt-6.1-sol · high | 88ff641e / train / walk-forward | Dokončeno | 24366 | 4872 | 0 |
| [20261107T204558440223Z-0782033d2bfb](../runs/20261107T204558440223Z-0782033d2bfb/outcome.json) | r2-20261107-204000z-directional-efficiency-dir-w10-m2-e50-f50 | Padi142 · gpt-6.1-sol · high | 88ff641e / train / walk-forward | Dokončeno | 25101 | 4846 | 0 |
| [20261107T204558444135Z-e276640bd89a](../runs/20261107T204558444135Z-e276640bd89a/outcome.json) | r2-20261107-204000z-directional-efficiency-dir-w10-m4-e20-f0 | Padi142 · gpt-6.1-sol · high | 88ff641e / train / walk-forward | Dokončeno | 26146 | 3657 | 0 |
| [20261107T204558445003Z-dc1515e5dba1](../runs/20261107T204558445003Z-dc1515e5dba1/outcome.json) | r2-20261107-204000z-directional-efficiency-dir-w10-m4-e20-f25 | Padi142 · gpt-6.1-sol · high | 88ff641e / train / walk-forward | Dokončeno | 26564 | 3799 | 0 |
| [20261107T204558485993Z-18b0f9e7c802](../runs/20261107T204558485993Z-18b0f9e7c802/outcome.json) | r2-20261107-204000z-directional-efficiency-dir-w30-m1-e20-f50 | Padi142 · gpt-6.1-sol · high | 88ff641e / train / walk-forward | Dokončeno | 25710 | 4354 | 0 |
| [20261107T204558517736Z-0e8bf59bd644](../runs/20261107T204558517736Z-0e8bf59bd644/outcome.json) | r2-20261107-204000z-directional-efficiency-dir-w10-m4-e50-f50 | Padi142 · gpt-6.1-sol · high | 88ff641e / train / walk-forward | Dokončeno | 25188 | 4846 | 0 |
| [20261107T204558569681Z-06d3674ef22f](../runs/20261107T204558569681Z-06d3674ef22f/outcome.json) | r2-20261107-204000z-directional-efficiency-dir-w30-m1-e20-f25 | Padi142 · gpt-6.1-sol · high | 88ff641e / train / walk-forward | Dokončeno | 25472 | 4045 | 0 |
| [20261107T204558594421Z-c0ab767260a3](../runs/20261107T204558594421Z-c0ab767260a3/outcome.json) | r2-20261107-204000z-directional-efficiency-dir-w30-m1-e50-f50 | Padi142 · gpt-6.1-sol · high | 88ff641e / train / walk-forward | Dokončeno | 25812 | 4802 | 0 |
| [20261107T204558600084Z-ecf40d9fc23a](../runs/20261107T204558600084Z-ecf40d9fc23a/outcome.json) | r2-20261107-204000z-directional-efficiency-dir-w30-m1-e20-f0 | Padi142 · gpt-6.1-sol · high | 88ff641e / train / walk-forward | Dokončeno | 24740 | 3979 | 0 |
| [20261107T204558601485Z-10a3628a64a1](../runs/20261107T204558601485Z-10a3628a64a1/outcome.json) | r2-20261107-204000z-directional-efficiency-dir-w10-m4-e50-f0 | Padi142 · gpt-6.1-sol · high | 88ff641e / train / walk-forward | Dokončeno | 23841 | 4896 | 0 |
| [20261107T204558605461Z-d715b1b580ed](../runs/20261107T204558605461Z-d715b1b580ed/outcome.json) | r2-20261107-204000z-directional-efficiency-dir-w30-m1-e50-f0 | Padi142 · gpt-6.1-sol · high | 88ff641e / train / walk-forward | Dokončeno | 25112 | 4802 | 0 |
| [20261107T204558607099Z-fc9d9d5fac90](../runs/20261107T204558607099Z-fc9d9d5fac90/outcome.json) | r2-20261107-204000z-directional-efficiency-dir-w30-m1-e50-f25 | Padi142 · gpt-6.1-sol · high | 88ff641e / train / walk-forward | Dokončeno | 25534 | 4802 | 0 |
| [20261107T204558688231Z-b2da93c24086](../runs/20261107T204558688231Z-b2da93c24086/outcome.json) | r2-20261107-204000z-directional-efficiency-dir-w30-m2-e20-f0 | Padi142 · gpt-6.1-sol · high | 88ff641e / train / walk-forward | Dokončeno | 24740 | 3979 | 0 |
| [20261107T204558816150Z-09ec5fb5c5d4](../runs/20261107T204558816150Z-09ec5fb5c5d4/outcome.json) | r2-20261107-204000z-directional-efficiency-dir-w30-m2-e20-f25 | Padi142 · gpt-6.1-sol · high | 88ff641e / train / walk-forward | Dokončeno | 25472 | 4045 | 0 |
| [20261107T204558933902Z-10828ec41cf0](../runs/20261107T204558933902Z-10828ec41cf0/outcome.json) | r2-20261107-204000z-directional-efficiency-dir-w30-m2-e50-f50 | Padi142 · gpt-6.1-sol · high | 88ff641e / train / walk-forward | Dokončeno | 25812 | 4802 | 0 |
| [20261107T204558939969Z-e902b6eaea16](../runs/20261107T204558939969Z-e902b6eaea16/outcome.json) | r2-20261107-204000z-directional-efficiency-dir-w30-m2-e50-f25 | Padi142 · gpt-6.1-sol · high | 88ff641e / train / walk-forward | Dokončeno | 25534 | 4802 | 0 |
| [20261107T204558952846Z-e2eb875d2ebe](../runs/20261107T204558952846Z-e2eb875d2ebe/outcome.json) | r2-20261107-204000z-directional-efficiency-dir-w30-m2-e20-f50 | Padi142 · gpt-6.1-sol · high | 88ff641e / train / walk-forward | Dokončeno | 25710 | 4354 | 0 |
| [20261107T204558961873Z-492392c22d17](../runs/20261107T204558961873Z-492392c22d17/outcome.json) | r2-20261107-204000z-directional-efficiency-dir-w30-m4-e20-f0 | Padi142 · gpt-6.1-sol · high | 88ff641e / train / walk-forward | Dokončeno | 24747 | 3979 | 0 |
| [20261107T204559022468Z-5d5797d2b265](../runs/20261107T204559022468Z-5d5797d2b265/outcome.json) | r2-20261107-204000z-directional-efficiency-dir-w30-m4-e20-f25 | Padi142 · gpt-6.1-sol · high | 88ff641e / train / walk-forward | Dokončeno | 25472 | 4045 | 0 |
| [20261107T204559261425Z-9785ea846961](../runs/20261107T204559261425Z-9785ea846961/outcome.json) | r2-20261107-204000z-directional-efficiency-dir-w30-m2-e50-f0 | Padi142 · gpt-6.1-sol · high | 88ff641e / train / walk-forward | Dokončeno | 25112 | 4802 | 0 |
| [20261107T204602987974Z-41f0071f98d4](../runs/20261107T204602987974Z-41f0071f98d4/outcome.json) | r2-20261107-204000z-directional-efficiency-dir-w30-m4-e20-f50 | Padi142 · gpt-6.1-sol · high | 88ff641e / train / walk-forward | Dokončeno | 25710 | 4354 | 0 |
| [20261107T204629664724Z-30b81ae5317c](../runs/20261107T204629664724Z-30b81ae5317c/outcome.json) | r2-20261107-204000z-directional-efficiency-sym-w1-m4 | Padi142 · gpt-6.1-sol · high | 88ff641e / train / walk-forward | Dokončeno | 28010 | 3729 | 0 |
| [20261107T204629666651Z-696135297b42](../runs/20261107T204629666651Z-696135297b42/outcome.json) | r2-20261107-204000z-directional-efficiency-sym-w1-m2 | Padi142 · gpt-6.1-sol · high | 88ff641e / train / walk-forward | Dokončeno | 23795 | 3704 | 0 |
| [20261107T204629669255Z-efd1e5a85296](../runs/20261107T204629669255Z-efd1e5a85296/outcome.json) | r2-20261107-204000z-directional-efficiency-dir-w30-m4-e50-f50 | Padi142 · gpt-6.1-sol · high | 88ff641e / train / walk-forward | Dokončeno | 25812 | 4802 | 0 |
| [20261107T204629670703Z-607b90c8870f](../runs/20261107T204629670703Z-607b90c8870f/outcome.json) | r2-20261107-204000z-directional-efficiency-dir-w30-m4-e50-f25 | Padi142 · gpt-6.1-sol · high | 88ff641e / train / walk-forward | Dokončeno | 25534 | 4802 | 0 |
| [20261107T204629671864Z-4f22560f4896](../runs/20261107T204629671864Z-4f22560f4896/outcome.json) | r2-20261107-204000z-directional-efficiency-sym-w3-m1 | Padi142 · gpt-6.1-sol · high | 88ff641e / train / walk-forward | Dokončeno | 10598 | 3700 | 0 |
| [20261107T204629676821Z-4269f3d76345](../runs/20261107T204629676821Z-4269f3d76345/outcome.json) | r2-20261107-204000z-directional-efficiency-sym-w1-m1 | Padi142 · gpt-6.1-sol · high | 88ff641e / train / walk-forward | Dokončeno | 15347 | 2941 | 0 |
| [20261107T204629721398Z-29750f7ddf0b](../runs/20261107T204629721398Z-29750f7ddf0b/outcome.json) | r2-20261107-204000z-directional-efficiency-sym-w3-m2 | Padi142 · gpt-6.1-sol · high | 88ff641e / train / walk-forward | Dokončeno | 20446 | 3806 | 0 |
| [20261107T204629730151Z-ae3ec70d8dcf](../runs/20261107T204629730151Z-ae3ec70d8dcf/outcome.json) | r2-20261107-204000z-directional-efficiency-sym-w10-m4 | Padi142 · gpt-6.1-sol · high | 88ff641e / train / walk-forward | Dokončeno | 20550 | 2738 | 0 |
| [20261107T204629751121Z-9a1a84bbea0c](../runs/20261107T204629751121Z-9a1a84bbea0c/outcome.json) | r2-20261107-204000z-directional-efficiency-sym-w3-m4 | Padi142 · gpt-6.1-sol · high | 88ff641e / train / walk-forward | Dokončeno | 27983 | 4058 | 0 |
| [20261107T204629804358Z-9bb704359889](../runs/20261107T204629804358Z-9bb704359889/outcome.json) | r2-20261107-204000z-directional-efficiency-sym-w10-m1 | Padi142 · gpt-6.1-sol · high | 88ff641e / train / walk-forward | Dokončeno | 15984 | 2680 | 0 |
| [20261107T204629814008Z-6147895b808f](../runs/20261107T204629814008Z-6147895b808f/outcome.json) | r2-20261107-204000z-directional-efficiency-sym-w10-m2 | Padi142 · gpt-6.1-sol · high | 88ff641e / train / walk-forward | Dokončeno | 15004 | 2752 | 0 |
| [20261107T204629819855Z-04932d88a45c](../runs/20261107T204629819855Z-04932d88a45c/outcome.json) | r2-20261107-204000z-directional-efficiency-sym-w30-m1 | Padi142 · gpt-6.1-sol · high | 88ff641e / train / walk-forward | Dokončeno | 20782 | 4184 | 0 |
| [20261107T204629839216Z-832aebb44504](../runs/20261107T204629839216Z-832aebb44504/outcome.json) | r2-20261107-204000z-directional-efficiency-sym-w30-m4 | Padi142 · gpt-6.1-sol · high | 88ff641e / train / walk-forward | Dokončeno | 20782 | 4184 | 0 |
| [20261107T204630323241Z-2070a689d6d3](../runs/20261107T204630323241Z-2070a689d6d3/outcome.json) | r2-20261107-204000z-directional-efficiency-sym-w30-m2 | Padi142 · gpt-6.1-sol · high | 88ff641e / train / walk-forward | Dokončeno | 20782 | 4184 | 0 |
| [20261107T204634071656Z-b2347a0e5914](../runs/20261107T204634071656Z-b2347a0e5914/outcome.json) | r2-20261107-204000z-directional-efficiency-dir-w30-m4-e50-f0 | Padi142 · gpt-6.1-sol · high | 88ff641e / train / walk-forward | Dokončeno | 25112 | 4802 | 0 |

Tabulka zahrnuje všechny dostupné vývojové pokusy včetně chyb. Výsledky testovací rezervy nečte. Čísla z různých podmínek nejsou automaticky srovnatelná.
<!-- experiment-catalog:end -->

| Field | Value |
| --- | --- |
| ID / round | r2-20261107-204000z-directional-efficiency / 2 |
| Member / model / effort | Padi142 / gpt-6.1-sol / high |
| Branch | experiments/r2-20261107-204000z-directional-efficiency |
| Created | 2026-11-07 20:40 UTC |
| Parent | [Ordinary execution ablations](../r2-20261107-201000z-ordinary-ablations/RESULTS.md), [R2 loss diagnosis](../r2-20261107-185500z-vol-regime-params/README.md) |
| Primary baseline | HB5-R2 MAX_POS=50, PULL_TH=0.6, TSL_MIN_US=0, OPPQ_LO=0, CAL_MODE=0; prior IOC-all winner |
| Other controls | Original HB5, HB5-R2 with original IOC gates, disabled-controller exact copy, accounting-only controller |
| Experimental code | [strategy.py](strategy.py), standalone HB5-derived policy |

## 1. Hypothesis, declared before measurement

Directional efficiency (absolute net midpoint change divided by sampled absolute path length) distinguishes persistent price moves from choppy volatility. Reducing inventory capacity against persistent movement should lower adverse inventory accumulation while retaining both directions in choppy markets. This is a new causal risk controller, not a new HB25 predictive feature or another constant forecast gate. Symmetric-cap ablations distinguish directional allocation from generic exposure reduction. Earlier slow-reversal and forecast quote-selection failures are retained as contrary evidence; this hypothesis uses trailing path efficiency and per-side capacity instead.

Success requires aggregate PnL >= max(1.05 * baseline, baseline + 1000), >=3/5 paired fold wins, >=4/5 positive folds, total penalty <= baseline+500, and maximum sampled fold drawdown <=1.10 * baseline. Compare to the freshly measured IOC-all control. If multiple candidates pass, choose the highest aggregate; within 2%, prefer a larger retained capacity, then a larger movement trigger. A selected candidate must reproduce on one remote repeat. Failed or inconclusive results are archived. No automatic active-strategy promotion or submission.

## Evaluation and prior exposure

User initially requested no split, then explicitly chose the remote runner's five folds because its HTTP API has no continuous option. Use that unchanged default: expanding-walk-forward-v1, five folds, initial train fraction 0.375, Round 2 train [67,3600000000) us only. Five reset accounts score [1350000041,3600000000), approximately 450 s each. Prefix reconstructs book and FIFO; online strategy state starts cold in each scored account. Native simulator, public depth 20, 5ms action latency, inventory penalty-free +/-100, potential limit 1000, penalty 10000/s. Strategy cap remains 50 except original-HB5 context control at 100.

Remote service invokes experiment.py run --config with automatic HB25 OLS prefix fitting. Keep the exact original _features AST and FEATS contract; OLS labels/horizon, feature intervals, purge receipts and learned coefficients are owned by the runner's per-fold records. New controller has no fitted transforms or labels. This differs from the earlier fixed-weight 41820 benchmark: remeasure every control; never claim the old number is directly comparable. Whole Round 2 already has economic exposure; no untouched holdout or private-generalization claim. Do not open validation/test/full tape in this suite.

## 2. Proposed mechanism and frozen budget

Sample observed midpoint at least 250 ms apart, retaining actual observation timestamps and cumulative absolute sampled midpoint changes. At every callback use the last sampled point at or before now-window as the anchor. Include current midpoint as the causal endpoint. Net move is current minus anchor; path is cumulative sampled path plus absolute current-minus-last-sampled-mid, minus anchor cumulative path. Require full warm-up. Efficiency is abs(net)/path (zero if path is zero), bounded [0,1]. Retain bounded history and reset per fold; no future interpolation.

Activate when abs(net)>=MOVE and efficiency>=EFF. Directional mode reduces the capacity against the net direction to floor(50*FRACTION); aligned side retains 50. Symmetric mode reduces both sides under the same activation. Existing positions are worked down through ordinary quotes; no forced controller liquidation or increased position band. Reserve same-side pending/canceling quantities before new quotes/takes, cancel oversized retained quotes when a cap falls, and keep the original fill guard/emergency unwind. A cancellation remains fillable during 5ms latency. Accounting-only control uses these same reservations with constant full limits.

Frozen unique-configuration budget: 72 directional configurations = WINDOW {1,3,10,30}s x MOVE {1,2,4} ticks x EFF {0.2,0.5} x FRACTION {0,0.25,0.5}; 12 symmetric controls = WINDOW {1,3,10,30}s x MOVE {1,2,4}, EFF=0.2, FRACTION=0.25; five controls listed above. Total 89 unique configurations / 445 scored folds, plus one unchanged selected-candidate repeat (5 folds) if any candidate passes. No adaptive extra tuning. All attempts including failures remain discoverable. Submit in capacity-aware waves, up to 24 concurrent uploads on the shared 32-slot node. Verify source identity and native backend, retain response/request/outcome and available remote artifacts, and report any unavailable evidence explicitly.

## 3. Results

Not run at registration. Exact sources must be committed before uploads. Test causal as-of/warm-up/trim, directional symmetry, cap changes and pending cancellation reservations, and default _features identity. Disabled-controller copy must match IOC-all fold metrics before interpreting new policies.

| UTC / attempt | Member / model / effort | Action | Result |
| --- | --- | --- | --- |
| 2026-11-07 20:40 / registration | Padi142 / gpt-6.1-sol / high | Freeze hypothesis, budget, fit recipe, risk rule and remote-only protocol | not run |

### Remote evidence boundary

The upload API returns run IDs, aggregate/fold metrics, native backend, engine settings and PnL-curve SHA-256 values. It does **not** export original worker requests, environment/source manifests, fit/feature interval receipts or PnL CSV bytes. Central `experiments/runs/<remote-run>/request.json` files in this campaign are explicitly labelled **client receipts**, with `evidence_origin=remote-http-client-receipt-v1`; they are not fabricated original worker requests. `remote-response.json` and `outcome.json` preserve the original API response and outcome; `source/strategy.py` is the exact uploaded file. Local immutable candidate manifests describe local source identities only. Remote originals remain on the allocated node. Source/environment compatibility beyond exported fields is unverified; no active promotion is justified from these partial receipts. The standard compare command will be attempted and its provenance limitation retained, rather than populating missing fields with guesses.

| UTC / attempt | Member / model / effort | Action | Result |
| --- | --- | --- | --- |
| 2026-11-07 20:43–20:44 / five controls | Padi142 / gpt-6.1-sol / high | Native remote default HB25 expanding fits | IOC-all 29032.03; reference 27174; original 9994.64; accounting-only 26399. Disabled copy matches every fold metric and all five curve hashes. |
| 2026-11-07 20:44 / frozen search | Padi142 / gpt-6.1-sol / high | Dispatch remaining 84 policies, up to 24 concurrent uploads | running; no parameter changes after results |

## Completed decision

Archive: all 89 configurations / 445 remote native folds completed; 0/84 new policies pass. Best 29242 vs 29032.03 (+0.72%), sampled DD 4451 vs 3170. [Full results](RESULTS.md). Newer volatility-gated baseline discovered after the initial pull is substantially stronger and becomes the next research parent.

| 2026-11-07 20:48 / closure | Padi142 / gpt-6.1-sol / high | Complete all frozen configurations and exported-field verification | archive; no candidate selected, so no conditional repeat; 7 unit checks and exact disabled-copy parity pass |
