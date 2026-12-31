/* 赛博本纪 · 本地画布卡面渲染器
 * 仅使用公开数据与 data:image/webp 角色图，在浏览器本地临时生成
 * 1080×1620 中英文角色卡、隐藏款卡与 1200×840 英文图鉴整页图。
 * 不读取个人卷，不依赖站点预渲染 PNG。
 */
(function () {
  'use strict';
  const SKY_STARS=[[57,1006,1,0.69],[189,1445,1,0.26],[160,1141,1.5,0.65],[187,346,1,0.62],[184,518,3,0.53],[254,1259,1,0.25],[833,870,2,0.3],[383,847,2,0.58],[297,475,1.5,0.45],[723,1166,1,0.82],[903,413,2,0.26],[196,815,1,0.23],[588,943,1.5,0.31],[487,1539,2,0.3],[701,493,3,0.2],[389,645,2,0.56],[538,1369,2,0.82],[812,240,2,0.78],[618,1322,2,0.23],[242,103,2,0.64],[142,1416,3,0.36],[357,1374,1.5,0.25],[252,728,3,0.44],[94,1195,1,0.35],[939,1349,1,0.82],[250,731,1.5,0.66],[919,356,3,0.21],[671,1093,2,0.76],[672,1049,1,0.75],[542,327,3,0.83],[830,95,2,0.5],[845,1007,2,0.33],[144,813,2,0.47],[91,315,1,0.56],[673,147,1.5,0.71],[1014,656,1.5,0.55],[616,1468,3,0.32],[244,1513,3,0.38],[883,1001,2,0.26],[171,1115,2,0.68],[1010,644,3,0.56],[215,131,1,0.67],[257,333,1.5,0.43],[359,464,3,0.78],[359,1154,1.5,0.8],[320,1550,1,0.19],[674,606,2,0.53],[490,1482,2,0.31],[79,953,3,0.65],[290,484,2,0.41],[759,799,1,0.69],[112,555,3,0.77],[507,1380,2,0.62],[472,114,1,0.5],[349,1015,1,0.84],[328,822,2,0.69],[352,548,2,0.44],[840,522,1.5,0.58],[911,1340,2,0.75],[731,1220,1.5,0.18],[973,1155,3,0.81],[734,1005,2,0.38],[441,860,1.5,0.55],[271,886,1,0.73],[293,1490,1.5,0.2],[1022,887,2,0.36],[155,1170,1,0.39],[791,1051,3,0.27],[93,677,2,0.71],[1001,882,1.5,0.54],[496,1163,1.5,0.22],[550,1014,3,0.35],[821,1024,1,0.78],[891,1534,2,0.33],[136,997,2,0.21],[627,847,2,0.59],[252,901,1.5,0.81],[745,958,1,0.77],[467,968,3,0.26],[1033,1550,2,0.46],[614,572,1,0.48],[185,1244,2,0.76],[936,446,1.5,0.61],[524,513,2,0.4],[1027,907,2,0.74],[657,946,3,0.4],[235,1379,1.5,0.78],[877,392,1,0.68],[155,1495,2,0.35],[843,967,3,0.3],[566,238,2,0.71],[599,1040,3,0.41],[752,938,3,0.28],[306,1275,2,0.38],[911,675,1,0.7],[168,1457,1.5,0.54],[651,1242,1.5,0.35],[602,667,3,0.57],[600,695,2,0.68],[706,1301,1.5,0.27],[191,1016,1.5,0.46],[1034,414,1.5,0.48],[181,1442,2,0.71],[544,453,3,0.4],[556,806,1.5,0.66],[539,675,1.5,0.31],[142,1556,3,0.57],[399,319,1,0.68],[973,1348,2,0.72],[111,245,1,0.72],[913,757,1.5,0.33],[424,892,3,0.37],[98,654,3,0.73],[111,242,3,0.28],[346,376,1,0.4],[600,339,3,0.83],[927,1489,1,0.39],[300,1286,3,0.8],[412,1113,3,0.46],[948,1372,1.5,0.83],[773,73,1.5,0.8],[626,81,1.5,0.67],[660,1375,1,0.78],[332,1396,1.5,0.5],[397,979,1.5,0.37],[760,793,1.5,0.36],[410,1400,2,0.83],[522,747,3,0.31],[469,1206,1,0.18],[591,733,3,0.46],[567,1262,3,0.5],[582,1177,1,0.17],[560,1453,1,0.83],[1010,622,3,0.36],[508,547,1.5,0.47],[295,847,1.5,0.64],[1025,516,1.5,0.58],[803,1277,2,0.4],[311,606,1,0.19],[450,862,1,0.49],[614,238,3,0.25],[564,1002,3,0.7],[1000,393,1,0.4],[1017,377,2,0.42],[947,303,1,0.27],[628,186,1,0.63],[543,138,2,0.54],[267,563,1,0.65],[822,1210,3,0.53],[103,136,1,0.55],[202,571,1,0.47],[127,223,1,0.22],[182,705,3,0.7],[340,712,1,0.73],[423,1311,1,0.76],[943,932,3,0.32],[526,1451,1.5,0.55],[705,93,1,0.64],[893,763,1.5,0.59],[196,160,3,0.79],[630,1207,1,0.64],[446,1326,2,0.23],[304,1031,2,0.53],[343,1399,3,0.51],[144,832,1,0.27],[46,354,1.5,0.25],[182,1570,1.5,0.63],[906,1246,1.5,0.65],[395,83,2,0.63],[451,822,2,0.72],[579,1502,2,0.31],[370,448,1,0.64],[744,912,2,0.76],[702,565,1.5,0.81],[717,535,3,0.66],[928,1491,1,0.52],[920,773,2,0.58],[301,572,2,0.81],[490,1235,1,0.6],[886,1199,1.5,0.85],[992,1197,2,0.22],[893,1378,2,0.77],[379,806,3,0.82],[784,850,1,0.65],[45,218,2,0.32],[480,1489,3,0.47],[373,1564,1.5,0.24],[893,1566,1,0.32],[131,440,3,0.23],[629,1101,3,0.63],[590,393,1,0.54],[289,923,2,0.45],[107,1091,2,0.34],[236,78,2,0.56],[145,740,3,0.55],[909,1522,1.5,0.61],[416,1323,1.5,0.68],[702,87,3,0.61],[837,387,3,0.57],[215,1190,2,0.31],[123,992,1,0.64],[567,738,2,0.29],[795,565,3,0.24],[177,708,1,0.73],[739,1024,1,0.2],[550,108,2,0.36],[188,796,1,0.33],[718,545,1,0.43],[903,542,2,0.74],[1019,745,2,0.43],[191,661,3,0.39],[405,1136,3,0.75],[244,548,2,0.66],[822,1276,2,0.71],[773,567,2,0.53],[98,608,2,0.32],[660,425,1.5,0.41],[632,1048,1,0.48],[102,270,1.5,0.18],[410,937,1,0.63],[955,816,1.5,0.49],[680,580,2,0.57],[411,329,1.5,0.73],[757,648,1.5,0.84],[741,1317,1.5,0.59],[55,842,3,0.76],[589,1346,1,0.41],[567,145,3,0.49],[963,197,2,0.68],[989,1322,2,0.67]];
  const BONUS_STARS=[[999,653,1,"#4c6a58"],[658,688,1,"#82917a"],[594,793,1,"#b8ac79"],[248,607,1,"#4c6a58"],[278,1330,1,"#4c6a58"],[160,235,2,"#82917a"],[483,100,2,"#b8ac79"],[803,943,1,"#4c6a58"],[262,132,2,"#82917a"],[725,412,2,"#4c6a58"],[804,802,2,"#82917a"],[637,636,2,"#82917a"],[638,235,1,"#4c6a58"],[787,1049,2,"#82917a"],[743,1375,1,"#4c6a58"],[870,425,2,"#82917a"],[741,1125,1,"#b8ac79"],[169,228,1,"#82917a"],[91,1223,1,"#b8ac79"],[339,1268,1,"#4c6a58"],[430,650,2,"#82917a"],[968,991,2,"#4c6a58"],[316,366,1,"#b8ac79"],[854,304,2,"#82917a"],[295,732,2,"#4c6a58"],[992,1273,1,"#82917a"],[223,980,1,"#4c6a58"],[697,912,1,"#4c6a58"],[218,522,2,"#4c6a58"],[279,176,2,"#82917a"],[818,250,1,"#4c6a58"],[859,832,1,"#4c6a58"],[89,215,1,"#82917a"],[613,462,1,"#82917a"],[273,247,1,"#b8ac79"],[593,1390,1,"#b8ac79"],[608,1202,1,"#82917a"],[154,923,1,"#4c6a58"],[507,762,2,"#82917a"],[885,398,2,"#b8ac79"],[881,905,1,"#b8ac79"],[901,1369,2,"#4c6a58"],[610,664,1,"#82917a"],[358,1200,2,"#b8ac79"],[104,643,1,"#4c6a58"],[698,345,1,"#b8ac79"],[798,941,1,"#4c6a58"],[1026,1412,1,"#82917a"],[627,1470,2,"#4c6a58"],[292,1208,1,"#82917a"],[787,617,1,"#82917a"],[438,108,1,"#b8ac79"],[940,882,1,"#b8ac79"],[82,414,2,"#82917a"],[815,925,1,"#82917a"],[768,627,1,"#b8ac79"],[757,1164,2,"#b8ac79"],[233,1137,2,"#82917a"],[323,236,1,"#4c6a58"],[936,1079,1,"#4c6a58"],[741,995,2,"#82917a"],[350,1455,1,"#82917a"],[409,678,1,"#82917a"],[216,853,1,"#82917a"],[960,1427,1,"#b8ac79"],[956,583,2,"#82917a"],[759,242,1,"#4c6a58"],[966,600,1,"#b8ac79"],[431,286,2,"#82917a"],[175,628,2,"#82917a"],[59,135,1,"#4c6a58"],[305,1214,2,"#82917a"],[95,893,1,"#82917a"],[257,801,2,"#4c6a58"],[688,245,1,"#b8ac79"],[573,870,2,"#b8ac79"],[421,660,1,"#b8ac79"],[989,1486,2,"#b8ac79"],[225,143,1,"#b8ac79"],[238,99,1,"#b8ac79"],[751,344,2,"#82917a"],[532,1512,1,"#b8ac79"],[865,157,1,"#b8ac79"],[830,1271,1,"#82917a"],[82,334,1,"#4c6a58"],[215,498,1,"#82917a"],[376,1329,1,"#b8ac79"],[653,953,2,"#82917a"],[596,1393,1,"#b8ac79"],[626,698,1,"#b8ac79"],[705,324,1,"#82917a"],[844,695,1,"#82917a"],[456,777,2,"#4c6a58"],[828,1392,2,"#4c6a58"],[267,706,1,"#82917a"],[111,143,1,"#b8ac79"],[489,1027,1,"#b8ac79"],[1005,908,1,"#4c6a58"],[374,131,2,"#82917a"],[508,414,1,"#82917a"],[641,1080,1,"#b8ac79"],[972,1336,2,"#82917a"],[885,1305,1,"#82917a"],[246,1413,1,"#4c6a58"],[519,66,1,"#b8ac79"],[443,581,1,"#b8ac79"],[86,922,1,"#82917a"],[1017,1435,2,"#b8ac79"],[946,618,2,"#4c6a58"],[199,1293,1,"#b8ac79"],[883,1113,1,"#b8ac79"],[820,308,1,"#82917a"],[536,1465,1,"#b8ac79"],[869,693,1,"#b8ac79"],[70,1125,2,"#4c6a58"],[596,1382,1,"#82917a"],[853,699,1,"#b8ac79"],[343,941,1,"#b8ac79"],[1012,1169,1,"#82917a"],[808,105,1,"#b8ac79"],[635,1211,1,"#4c6a58"],[757,346,2,"#4c6a58"],[765,695,1,"#4c6a58"],[899,1252,1,"#4c6a58"],[866,129,2,"#82917a"],[1010,1354,1,"#b8ac79"],[322,617,2,"#b8ac79"],[483,1360,2,"#4c6a58"],[948,464,2,"#b8ac79"],[801,1446,1,"#b8ac79"],[891,329,1,"#4c6a58"],[552,185,2,"#b8ac79"],[971,351,1,"#4c6a58"],[666,850,1,"#b8ac79"],[828,1231,1,"#4c6a58"],[703,96,1,"#4c6a58"],[867,88,1,"#b8ac79"],[649,1109,2,"#82917a"],[60,1077,1,"#82917a"],[385,645,2,"#b8ac79"],[678,130,1,"#4c6a58"],[366,295,1,"#4c6a58"],[195,1254,2,"#4c6a58"],[680,936,2,"#4c6a58"],[880,410,2,"#b8ac79"],[601,1385,2,"#b8ac79"],[1006,482,1,"#82917a"],[724,1289,1,"#b8ac79"],[787,321,1,"#b8ac79"],[492,792,1,"#4c6a58"],[745,1085,1,"#82917a"],[838,263,2,"#4c6a58"],[203,817,2,"#82917a"],[522,504,1,"#b8ac79"],[615,566,1,"#4c6a58"],[629,1273,1,"#4c6a58"],[805,372,1,"#b8ac79"],[433,1364,1,"#4c6a58"],[509,169,1,"#82917a"],[409,482,1,"#b8ac79"],[849,1439,1,"#82917a"],[146,936,1,"#4c6a58"],[465,1149,2,"#82917a"],[437,1373,2,"#4c6a58"],[230,1217,2,"#4c6a58"],[76,133,1,"#b8ac79"],[202,276,2,"#b8ac79"],[842,1399,2,"#82917a"],[1021,862,2,"#b8ac79"],[199,898,1,"#4c6a58"],[594,622,2,"#b8ac79"],[1027,1283,2,"#b8ac79"],[635,1332,2,"#b8ac79"],[462,1442,2,"#4c6a58"],[666,610,1,"#b8ac79"],[399,1548,1,"#4c6a58"],[965,748,1,"#b8ac79"],[135,1054,1,"#82917a"],[785,171,1,"#b8ac79"],[827,221,1,"#4c6a58"],[171,99,2,"#b8ac79"],[284,807,1,"#4c6a58"],[668,251,2,"#b8ac79"],[761,593,1,"#4c6a58"],[271,1467,1,"#b8ac79"],[203,1067,2,"#82917a"],[815,896,1,"#82917a"],[608,513,2,"#82917a"],[922,165,2,"#82917a"],[971,704,2,"#b8ac79"],[171,193,1,"#4c6a58"],[170,436,1,"#82917a"],[342,317,1,"#4c6a58"],[155,1432,1,"#82917a"],[353,1229,2,"#82917a"],[991,1328,1,"#b8ac79"],[832,872,2,"#b8ac79"],[665,637,2,"#4c6a58"],[842,1400,1,"#b8ac79"],[707,137,1,"#b8ac79"],[457,1371,2,"#4c6a58"],[181,1037,1,"#b8ac79"],[422,1371,1,"#4c6a58"],[608,348,2,"#b8ac79"],[248,1501,1,"#82917a"],[951,1241,1,"#4c6a58"],[367,1055,2,"#4c6a58"],[877,611,1,"#82917a"],[586,1044,1,"#b8ac79"],[497,922,1,"#4c6a58"],[778,480,1,"#4c6a58"],[941,892,1,"#b8ac79"],[938,615,1,"#82917a"],[903,520,1,"#4c6a58"],[59,1365,2,"#82917a"],[578,472,1,"#4c6a58"],[233,903,1,"#4c6a58"],[985,145,2,"#4c6a58"],[124,1535,1,"#4c6a58"],[237,820,1,"#b8ac79"],[639,113,2,"#82917a"],[768,727,2,"#82917a"],[949,1347,1,"#4c6a58"],[328,184,1,"#4c6a58"],[148,183,1,"#4c6a58"],[137,567,1,"#4c6a58"],[763,961,2,"#82917a"],[560,1059,2,"#b8ac79"],[881,154,1,"#b8ac79"],[734,410,1,"#82917a"],[569,1339,1,"#4c6a58"],[636,883,1,"#82917a"],[674,1248,2,"#4c6a58"],[391,1127,2,"#b8ac79"],[999,1092,1,"#82917a"],[426,239,1,"#82917a"],[915,1495,1,"#b8ac79"],[731,1335,2,"#82917a"],[352,519,1,"#4c6a58"],[719,130,1,"#4c6a58"],[942,730,1,"#b8ac79"],[637,829,2,"#82917a"],[976,510,2,"#4c6a58"],[971,1108,1,"#4c6a58"],[258,928,2,"#4c6a58"],[606,244,1,"#b8ac79"],[732,166,1,"#82917a"],[129,854,1,"#b8ac79"],[876,522,1,"#82917a"],[878,420,2,"#b8ac79"],[445,184,2,"#b8ac79"],[1006,1122,1,"#4c6a58"],[261,757,1,"#4c6a58"],[850,1169,1,"#82917a"],[808,1527,1,"#4c6a58"],[851,860,1,"#4c6a58"],[248,1158,1,"#4c6a58"],[636,507,1,"#4c6a58"],[522,121,2,"#b8ac79"],[666,1533,1,"#4c6a58"],[283,1178,1,"#b8ac79"],[513,213,1,"#82917a"],[408,1378,2,"#82917a"],[399,235,1,"#82917a"],[216,1453,1,"#82917a"],[947,458,1,"#82917a"],[633,1433,1,"#82917a"],[955,1332,1,"#4c6a58"],[145,398,2,"#4c6a58"],[822,163,1,"#4c6a58"],[281,207,2,"#4c6a58"],[252,843,2,"#4c6a58"],[403,533,1,"#b8ac79"],[759,298,1,"#82917a"],[391,323,2,"#4c6a58"],[1016,1005,1,"#b8ac79"],[365,618,1,"#82917a"],[779,1058,1,"#4c6a58"],[657,1532,2,"#82917a"],[600,1231,1,"#b8ac79"],[250,1294,1,"#b8ac79"],[682,1522,1,"#b8ac79"],[854,867,2,"#82917a"],[367,426,1,"#4c6a58"],[537,312,2,"#b8ac79"],[874,248,2,"#b8ac79"],[883,240,1,"#82917a"],[932,1334,1,"#4c6a58"],[944,946,1,"#82917a"],[797,760,1,"#82917a"],[982,1429,2,"#b8ac79"],[404,841,1,"#b8ac79"],[411,489,2,"#82917a"],[205,1380,1,"#82917a"],[446,534,1,"#4c6a58"],[773,898,1,"#b8ac79"],[414,98,1,"#b8ac79"],[472,1340,2,"#4c6a58"],[1024,1512,1,"#b8ac79"],[74,995,1,"#4c6a58"],[294,1217,1,"#4c6a58"],[705,1274,2,"#82917a"],[422,293,2,"#b8ac79"],[291,1034,1,"#4c6a58"],[560,541,1,"#82917a"],[530,68,1,"#b8ac79"],[526,799,1,"#4c6a58"],[134,525,1,"#b8ac79"],[958,354,2,"#4c6a58"],[414,1186,1,"#b8ac79"],[792,293,1,"#b8ac79"],[776,1403,1,"#b8ac79"],[171,1332,2,"#4c6a58"],[1007,1244,1,"#4c6a58"],[532,1324,2,"#82917a"],[952,760,1,"#4c6a58"],[907,1476,1,"#b8ac79"],[63,536,1,"#82917a"],[61,959,2,"#b8ac79"],[280,389,1,"#b8ac79"],[174,1116,2,"#82917a"],[744,1152,2,"#b8ac79"],[184,1086,1,"#82917a"],[354,1450,2,"#82917a"],[901,202,1,"#4c6a58"],[650,169,2,"#4c6a58"],[601,795,1,"#82917a"],[573,994,1,"#4c6a58"],[197,537,1,"#82917a"],[157,654,2,"#82917a"],[323,1066,1,"#4c6a58"],[65,977,1,"#82917a"],[699,1251,1,"#82917a"],[674,1450,1,"#82917a"],[914,139,2,"#4c6a58"],[828,1185,1,"#82917a"],[973,1478,1,"#4c6a58"],[1012,1330,1,"#82917a"],[98,228,2,"#b8ac79"],[522,703,1,"#b8ac79"],[854,1361,1,"#b8ac79"],[359,1021,1,"#4c6a58"],[68,710,1,"#4c6a58"],[556,1020,1,"#82917a"],[70,1010,1,"#82917a"],[653,534,2,"#82917a"],[125,171,2,"#4c6a58"],[288,545,2,"#b8ac79"],[651,569,2,"#b8ac79"],[925,603,1,"#82917a"],[764,988,1,"#4c6a58"],[108,531,1,"#4c6a58"],[391,1301,1,"#82917a"],[297,219,1,"#82917a"],[967,985,1,"#4c6a58"],[957,867,2,"#82917a"],[788,1235,1,"#4c6a58"],[828,899,1,"#4c6a58"],[872,194,1,"#82917a"],[127,678,1,"#82917a"],[571,630,2,"#b8ac79"],[831,141,1,"#82917a"],[595,903,1,"#4c6a58"],[343,100,1,"#82917a"],[893,164,2,"#4c6a58"],[556,405,1,"#b8ac79"],[665,1544,1,"#4c6a58"],[198,1476,1,"#4c6a58"],[246,650,2,"#82917a"],[938,965,1,"#b8ac79"],[693,1238,1,"#82917a"],[650,837,1,"#82917a"],[367,772,2,"#82917a"],[121,180,1,"#4c6a58"],[417,635,1,"#b8ac79"],[67,1539,1,"#4c6a58"],[984,1172,1,"#82917a"],[671,618,1,"#82917a"],[581,668,2,"#b8ac79"],[616,393,2,"#4c6a58"],[822,939,1,"#4c6a58"],[853,642,1,"#4c6a58"],[223,708,2,"#82917a"],[917,1293,2,"#b8ac79"],[703,935,1,"#b8ac79"],[804,503,2,"#82917a"],[930,1182,2,"#4c6a58"],[93,330,2,"#4c6a58"],[98,633,1,"#4c6a58"],[215,980,1,"#82917a"],[53,1145,1,"#b8ac79"],[234,1463,2,"#4c6a58"],[220,545,1,"#82917a"],[163,995,1,"#b8ac79"],[66,1263,2,"#4c6a58"],[667,604,2,"#82917a"],[108,648,1,"#82917a"],[706,1441,1,"#b8ac79"],[949,1242,1,"#4c6a58"],[169,1394,1,"#4c6a58"],[838,1255,1,"#b8ac79"],[378,1176,1,"#b8ac79"],[984,1450,1,"#4c6a58"],[421,77,1,"#b8ac79"],[348,1313,1,"#82917a"],[706,1032,1,"#82917a"],[300,286,1,"#4c6a58"],[399,1022,2,"#82917a"],[717,826,2,"#b8ac79"],[823,647,1,"#82917a"],[424,584,2,"#4c6a58"],[191,1111,1,"#b8ac79"],[849,450,1,"#4c6a58"],[498,110,1,"#4c6a58"],[152,379,1,"#b8ac79"],[657,534,2,"#b8ac79"],[647,922,1,"#4c6a58"],[164,1473,1,"#82917a"],[369,1457,1,"#b8ac79"],[379,395,1,"#82917a"],[421,849,2,"#b8ac79"],[64,1496,1,"#b8ac79"],[437,80,2,"#4c6a58"],[728,421,1,"#b8ac79"],[690,409,1,"#4c6a58"],[521,187,1,"#b8ac79"],[496,601,1,"#82917a"],[803,950,1,"#4c6a58"],[456,781,1,"#82917a"],[141,1325,2,"#4c6a58"],[155,68,2,"#82917a"],[837,398,2,"#b8ac79"],[933,389,2,"#b8ac79"],[673,1031,2,"#82917a"],[951,596,1,"#b8ac79"],[727,725,1,"#4c6a58"],[299,1500,2,"#b8ac79"],[594,232,1,"#b8ac79"],[918,113,1,"#b8ac79"],[355,1465,2,"#b8ac79"],[519,1308,1,"#4c6a58"],[722,426,1,"#4c6a58"],[528,1491,1,"#4c6a58"],[65,128,1,"#4c6a58"],[745,1236,2,"#4c6a58"],[95,342,1,"#82917a"],[811,369,2,"#82917a"],[977,419,2,"#b8ac79"],[923,1380,2,"#82917a"],[312,499,1,"#4c6a58"],[227,736,2,"#82917a"],[557,1172,1,"#82917a"],[77,761,1,"#b8ac79"],[928,1258,2,"#82917a"],[1022,1027,2,"#b8ac79"],[554,651,1,"#82917a"],[897,851,2,"#b8ac79"],[392,1153,1,"#82917a"],[579,1259,1,"#4c6a58"],[895,1519,2,"#82917a"],[973,657,1,"#82917a"],[988,922,1,"#82917a"],[79,1019,1,"#b8ac79"],[912,263,1,"#b8ac79"],[1005,113,1,"#b8ac79"],[812,238,1,"#b8ac79"],[428,404,1,"#82917a"],[611,304,2,"#82917a"],[560,99,1,"#b8ac79"],[608,1162,1,"#4c6a58"],[301,270,1,"#4c6a58"],[126,115,2,"#82917a"],[509,92,2,"#b8ac79"],[538,708,1,"#b8ac79"],[324,405,1,"#b8ac79"],[308,206,2,"#b8ac79"],[123,287,1,"#4c6a58"],[825,1269,2,"#b8ac79"],[215,876,2,"#82917a"],[849,619,1,"#b8ac79"],[968,1202,2,"#82917a"],[537,1345,1,"#4c6a58"],[330,402,1,"#b8ac79"],[551,1547,1,"#b8ac79"],[728,64,1,"#4c6a58"],[794,462,1,"#4c6a58"],[751,326,1,"#4c6a58"],[381,1088,1,"#b8ac79"],[357,1011,2,"#b8ac79"],[497,1467,1,"#82917a"],[872,1506,2,"#82917a"],[760,175,1,"#82917a"],[447,454,2,"#4c6a58"],[183,735,1,"#82917a"],[69,1346,1,"#82917a"],[392,910,2,"#b8ac79"],[474,1086,2,"#4c6a58"],[649,1062,2,"#82917a"],[825,1248,1,"#82917a"],[509,1139,2,"#b8ac79"]];

  const ART = window.BENJI_ART = window.BENJI_ART || {};
  const pending = {};
  let artBase = typeof window.BENJI_ART_BASE === 'string' ? window.BENJI_ART_BASE : 'art/';

  const ZH_SERIF = '"STKaiti","KaiTi","Kaiti SC","SimSun",serif';
  const EN_SERIF = '"Georgia","Times New Roman","STKaiti","KaiTi",serif';
  const SANS = '"Microsoft YaHei","PingFang SC","Hiragino Sans GB","Noto Sans CJK SC",system-ui,sans-serif';
  const EN_SANS = '"Segoe UI","Helvetica Neue",Arial,"Microsoft YaHei",system-ui,sans-serif';

  function setArtBase(v) {
    if (typeof v === 'string' && v) artBase = v.endsWith('/') ? v : v + '/';
  }

  function hasArt(key) {
    return typeof ART[key] === 'string' && ART[key].slice(0, 11) === 'data:image/';
  }

  function currentBase() {
    const v = window.BENJI_ART_BASE;
    if (typeof v === 'string' && v) return v.endsWith('/') ? v : v + '/';
    return artBase;
  }

  function ensureArt(key) {
    if (hasArt(key)) return Promise.resolve(ART[key]);
    if (!key) return Promise.reject(new Error('missing art key'));
    if (pending[key]) return pending[key];
    pending[key] = new Promise(function (resolve, reject) {
      const s = document.createElement('script');
      s.async = true;
      s.src = currentBase() + encodeURIComponent(String(key)) + '.js';
      s.onload = function () {
        pending[key] = null;
        if (hasArt(key)) resolve(ART[key]);
        else reject(new Error('art unavailable: ' + key));
      };
      s.onerror = function () {
        pending[key] = null;
        if (s.parentNode) s.parentNode.removeChild(s);
        reject(new Error('art load failed: ' + key));
      };
      (document.head || document.documentElement).appendChild(s);
    });
    return pending[key];
  }

  function loadImage(src) {
    return new Promise(function (resolve, reject) {
      const img = new Image();
      img.decoding = 'async';
      img.onload = function () { resolve(img); };
      img.onerror = function () { reject(new Error('image load failed')); };
      img.src = src;
    });
  }

  function hexRgb(hex, fallback) {
    const s = String(hex || '').trim().replace(/^#/, '');
    if (!/^[0-9a-f]{6}$/i.test(s)) return fallback || [137, 195, 250];
    return [parseInt(s.slice(0, 2), 16), parseInt(s.slice(2, 4), 16), parseInt(s.slice(4, 6), 16)];
  }

  function rgb(c, a) {
    return 'rgba(' + c[0] + ',' + c[1] + ',' + c[2] + ',' + (a == null ? 1 : a) + ')';
  }

  function fontString(style, weight, size, family) {
    return [style || '', weight || '', size + 'px', family].filter(Boolean).join(' ');
  }

  function setFont(ctx, style, weight, size, family) {
    ctx.font = fontString(style, weight, size, family);
  }

  function fitSize(ctx, text, style, weight, family, maxSize, minSize, maxWidth, letterSpacing) {
    const str = String(text == null ? '' : text);
    let size = maxSize;
    const spacingPx = letterSpacing ? letterSpacing * size : 0;
    if (typeof ctx.letterSpacing === 'string') ctx.letterSpacing = spacingPx + 'px';
    setFont(ctx, style, weight, size, family);
    let w = ctx.measureText(str).width;
    if (maxWidth && w > maxWidth && w > 0) {
      size = Math.max(minSize || 12, Math.floor(size * maxWidth / w));
      setFont(ctx, style, weight, size, family);
      if (typeof ctx.letterSpacing === 'string') ctx.letterSpacing = (letterSpacing ? letterSpacing * size : 0) + 'px';
      w = ctx.measureText(str).width;
    }
    return { size: size, width: w };
  }

  function drawCenteredLine(ctx, text, cx, top, font, options) {
    const o = options || {};
    const str = String(text == null ? '' : text);
    const fitted = fitSize(ctx, str, o.style, o.weight, font, o.size, o.minSize || 12, o.maxWidth || 980, o.letterSpacing || 0);
    const lh = o.lineHeight || 1.2;
    ctx.save();
    if (typeof ctx.letterSpacing === 'string') ctx.letterSpacing = ((o.letterSpacing || 0) * fitted.size) + 'px';
    setFont(ctx, o.style, o.weight, fitted.size, font);
    ctx.fillStyle = o.color || '#fff0cf';
    ctx.textAlign = 'center';
    ctx.textBaseline = 'middle';
    if (o.letterSpacing && typeof ctx.letterSpacing !== 'string') ctx.letterSpacing = '0px';
    const x = cx + ((o.letterSpacing || 0) * fitted.size) / 2;
    ctx.fillText(str, x, top + fitted.size * lh / 2);
    ctx.restore();
    return fitted;
  }

  function drawTwoLineVerse(ctx, lines, cx, top, font, options) {
    const o = options || {};
    const lh = o.lineHeight || 1.5;
    let size = o.size;
    let spacing = o.letterSpacing || 0;
    const arr = [String(lines && lines[0] || ''), String(lines && lines[1] || '')];
    setFont(ctx, o.style, o.weight, size, font);
    if (typeof ctx.letterSpacing === 'string') ctx.letterSpacing = (spacing * size) + 'px';
    let maxW = 0;
    for (const line of arr) maxW = Math.max(maxW, ctx.measureText(line).width);
    if (o.maxWidth && maxW > o.maxWidth && maxW > 0) {
      const k = o.maxWidth / maxW;
      size = Math.max(16, Math.floor(size * k));
      if (typeof ctx.letterSpacing === 'string') ctx.letterSpacing = (spacing * size) + 'px';
      setFont(ctx, o.style, o.weight, size, font);
    }
    ctx.save();
    ctx.fillStyle = o.color || '#fff0cf';
    ctx.textAlign = 'center';
    ctx.textBaseline = 'middle';
    for (let i = 0; i < arr.length; i++) {
      const line = arr[i];
      const lineWidth = ctx.measureText(line).width;
      const scale = o.maxWidth && lineWidth > o.maxWidth ? o.maxWidth / lineWidth : 1;
      const y = top + size * lh * (i + 0.5);
      const x = cx + (spacing * size) / 2;
      if (scale !== 1) {
        ctx.save();
        ctx.translate(x, y);
        ctx.scale(scale, 1);
        ctx.fillText(line, 0, 0);
        ctx.restore();
      } else {
        ctx.fillText(line, x, y);
      }
    }
    ctx.restore();
  }

  function roundRectPath(ctx, x, y, w, h, r) {
    const rad = Math.max(0, Math.min(r, w / 2, h / 2));
    ctx.beginPath();
    ctx.moveTo(x + rad, y);
    ctx.lineTo(x + w - rad, y);
    ctx.quadraticCurveTo(x + w, y, x + w, y + rad);
    ctx.lineTo(x + w, y + h - rad);
    ctx.quadraticCurveTo(x + w, y + h, x + w - rad, y + h);
    ctx.lineTo(x + rad, y + h);
    ctx.quadraticCurveTo(x, y + h, x, y + h - rad);
    ctx.lineTo(x, y + rad);
    ctx.quadraticCurveTo(x, y, x + rad, y);
    ctx.closePath();
  }

  function drawSky(ctx) {
    ctx.save();
    ctx.fillStyle = '#fff6dc';
    for (const s of SKY_STARS) {
      ctx.globalAlpha = s[3];
      ctx.beginPath();
      ctx.arc(s[0], s[1], s[2], 0, Math.PI * 2);
      ctx.fill();
    }
    ctx.globalAlpha = 1;
    ctx.strokeStyle = '#dbb677';
    ctx.lineWidth = 2;
    ctx.strokeRect(36, 36, 1008, 1548);
    ctx.globalAlpha = 0.55;
    ctx.beginPath();
    ctx.moveTo(52, 205); ctx.lineTo(52, 1415);
    ctx.moveTo(1028, 205); ctx.lineTo(1028, 1415);
    ctx.moveTo(205, 52); ctx.lineTo(875, 52);
    ctx.moveTo(205, 1568); ctx.lineTo(875, 1568);
    ctx.stroke();
    ctx.globalAlpha = 1;
    const corners = [[0, 0, 1, 1], [1080, 0, -1, 1], [0, 1620, 1, -1], [1080, 1620, -1, -1]];
    for (const c of corners) {
      ctx.save();
      ctx.translate(c[0], c[1]);
      ctx.scale(c[2], c[3]);
      ctx.strokeStyle = '#dbb677';
      ctx.lineWidth = 2;
      ctx.beginPath();
      ctx.moveTo(36, 243); ctx.lineTo(36, 36); ctx.lineTo(243, 36);
      ctx.moveTo(52, 207); ctx.quadraticCurveTo(52, 52, 207, 52);
      ctx.moveTo(75, 156); ctx.lineTo(75, 75); ctx.lineTo(156, 75);
      ctx.moveTo(36, 155); ctx.lineTo(57, 134); ctx.lineTo(36, 113);
      ctx.moveTo(155, 36); ctx.lineTo(134, 57); ctx.lineTo(113, 36);
      ctx.stroke();
      ctx.fillStyle = '#f7d391';
      ctx.beginPath();
      const pts = [[75,54],[80,70],[96,75],[80,80],[75,96],[70,80],[54,75],[70,70]];
      for (let i = 0; i < pts.length; i++) {
        if (i === 0) ctx.moveTo(pts[i][0], pts[i][1]);
        else ctx.lineTo(pts[i][0], pts[i][1]);
      }
      ctx.closePath();
      ctx.fill();
      ctx.restore();
    }
    ctx.restore();
  }

  function drawDial(ctx, idx) {
    const size = 1080 * 0.82;
    const scale = size / 860;
    const cx = 540;
    const cy = 1620 * 0.18 + size / 2;
    ctx.save();
    ctx.translate(cx, cy);
    ctx.scale(scale, scale);
    ctx.strokeStyle = '#e7c285';
    ctx.fillStyle = '#e7c285';
    ctx.lineWidth = 2;
    ctx.globalAlpha = 0.5;
    for (const deg of [-32, 32]) {
      ctx.save();
      ctx.rotate(deg * Math.PI / 180);
      ctx.beginPath();
      ctx.ellipse(0, 0, 391, 293, 0, 0, Math.PI * 2);
      ctx.stroke();
      ctx.restore();
    }
    ctx.globalAlpha = 1;
    ctx.beginPath(); ctx.arc(0, 0, 395, 0, Math.PI * 2); ctx.stroke();
    ctx.globalAlpha = 0.55;
    ctx.beginPath(); ctx.arc(0, 0, 361, 0, Math.PI * 2); ctx.stroke();
    ctx.globalAlpha = 1;
    for (let i = 0; i < 72; i++) {
      ctx.save();
      ctx.rotate(i * 5 * Math.PI / 180);
      ctx.beginPath();
      ctx.moveTo(0, -386);
      ctx.lineTo(0, -386 + (i % 6 === 0 ? 26 : 10));
      ctx.stroke();
      ctx.restore();
    }
    ctx.save();
    ctx.rotate((idx || 0) * 360 / 22 * Math.PI / 180);
    ctx.beginPath();
    const p = [[0,-426],[9,-405],[32,-395],[9,-386],[0,-362],[-9,-386],[-32,-395],[-9,-405]];
    for (let i = 0; i < p.length; i++) {
      if (i === 0) ctx.moveTo(p[i][0], p[i][1]);
      else ctx.lineTo(p[i][0], p[i][1]);
    }
    ctx.closePath();
    ctx.fill();
    ctx.restore();
    ctx.restore();
  }

  async function renderCardCanvas(opts) {
    const lang = opts.lang === 'en' ? 'en' : 'zh';
    const img = await loadImage(opts.still);
    let sigilImg = null;
    if (opts.sigil) {
      const svg = '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 100">' + opts.sigil + '</svg>';
      try { sigilImg = await loadImage('data:image/svg+xml;charset=utf-8,' + encodeURIComponent(svg)); } catch (e) { sigilImg = null; }
    }
    const canvas = document.createElement('canvas');
    canvas.width = 1080;
    canvas.height = 1620;
    const ctx = canvas.getContext('2d');
    if (!ctx) throw new Error('canvas unavailable');

    ctx.fillStyle = '#090817';
    ctx.fillRect(0, 0, 1080, 1620);
    const glow = hexRgb(opts.glow, [137, 195, 250]);
    const tint = [Math.floor(glow[0] / 3), Math.floor(glow[1] / 3), Math.floor(glow[2] / 3)];
    const bg = ctx.createRadialGradient(540, 664.2, 0, 540, 664.2, 1120);
    bg.addColorStop(0, rgb(tint));
    bg.addColorStop(0.32, '#2c2049');
    bg.addColorStop(0.54, '#12132d');
    bg.addColorStop(0.87, '#090817');
    ctx.fillStyle = bg;
    ctx.fillRect(0, 0, 1080, 1620);

    drawSky(ctx);
    drawDial(ctx, opts.idx || 0);

    ctx.save();
    ctx.shadowColor = 'rgba(14,9,27,0.56)';
    ctx.shadowBlur = 22;
    ctx.shadowOffsetY = 22;
    ctx.imageSmoothingEnabled = true;
    ctx.imageSmoothingQuality = 'high';
    ctx.drawImage(img, 140.4, 268.92, 799.2, 799.2);
    ctx.restore();

    const badgeX = 540, badgeY = 1080, badgeSize = 118.8;
    ctx.save();
    ctx.translate(badgeX, badgeY);
    ctx.rotate(Math.PI / 4);
    ctx.fillStyle = '#211831';
    ctx.strokeStyle = '#e7c285';
    ctx.lineWidth = 2.16;
    ctx.fillRect(-badgeSize / 2, -badgeSize / 2, badgeSize, badgeSize);
    ctx.strokeRect(-badgeSize / 2, -badgeSize / 2, badgeSize, badgeSize);
    ctx.restore();
    if (sigilImg) {
      ctx.save();
      ctx.translate(badgeX, badgeY);
      ctx.rotate(-Math.PI / 4);
      const s = badgeSize * 0.85;
      ctx.drawImage(sigilImg, -s / 2, -s / 2, s, s);
      ctx.restore();
    }

    if (lang === 'en') {
      ctx.save();
      if ('fontVariantCaps' in ctx) ctx.fontVariantCaps = 'small-caps';
      drawCenteredLine(ctx, 'Cyber Benji', 540, 1620 * 0.07, EN_SERIF, {
        weight: '400', size: 47.52, lineHeight: 1.0, color: '#f7d99a', letterSpacing: 0.14, maxWidth: 900
      });
      ctx.restore();
      drawCenteredLine(ctx, opts.alias, 540, 1620 * 0.12, EN_SERIF, {
        style: 'italic', weight: '400', size: 46.98, lineHeight: 1.1, color: '#ffe4af', letterSpacing: 0, maxWidth: 960
      });
      drawCenteredLine(ctx, opts.name, 540, 1620 * 0.725, EN_SERIF, {
        weight: '700', size: 77.76, lineHeight: 1.2, color: '#fff0cf', letterSpacing: 0, maxWidth: 960
      });
      drawTwoLineVerse(ctx, opts.verse || ['', ''], 540, 1620 * 0.81, EN_SERIF, {
        style: 'italic', weight: '400', size: 41.904, lineHeight: 1.45, color: '#fff0cf', letterSpacing: 0, maxWidth: 1000
      });
    } else {
      drawCenteredLine(ctx, '赛博本纪', 540, 1620 * 0.07, ZH_SERIF, {
        weight: '400', size: 46.44, lineHeight: 1.2, color: '#f7d99a', letterSpacing: 0.38, maxWidth: 900
      });
      drawCenteredLine(ctx, '✧　' + opts.alias + '　✧', 540, 1620 * 0.12, ZH_SERIF, {
        weight: '700', size: 46.44, lineHeight: 1.35, color: '#ffe4af', letterSpacing: 0.08, maxWidth: 980
      });
      drawCenteredLine(ctx, opts.name, 540, 1620 * 0.72, ZH_SERIF, {
        weight: '700', size: 108, lineHeight: 1.1, color: '#fff0cf', letterSpacing: 0.13, maxWidth: 960
      });
      drawTwoLineVerse(ctx, opts.verse || ['', ''], 540, 1620 * 0.82, ZH_SERIF, {
        weight: '400', size: 46.98, lineHeight: 1.5, color: '#fff0cf', letterSpacing: 0, maxWidth: 1000
      });
    }
    drawCenteredLine(ctx, '✦　' + (opts.rarity || '') + '　✦', 540, 1620 * 0.923, EN_SERIF, {
      weight: '700', size: 37.8, lineHeight: 1.2, color: '#f2c77c', letterSpacing: 0.18, maxWidth: 920
    });
    return canvas;
  }

  async function renderCard(opts) {
    const canvas = await renderCardCanvas(opts);
    return {
      key: opts.key,
      lang: opts.lang === 'en' ? 'en' : 'zh',
      width: canvas.width,
      height: canvas.height,
      dataUrl: canvas.toDataURL('image/png'),
      canvas: canvas
    };
  }

  async function renderBonusCard(opts) {
    const lang = opts.lang === 'en' ? 'en' : 'zh';
    const img = await loadImage(opts.still);
    const canvas = document.createElement('canvas');
    canvas.width = 1080;
    canvas.height = 1620;
    const ctx = canvas.getContext('2d');
    const gold = '#f4cc81', ivory = '#fff2cf', mint = '#bcdfbd', red = '#b1372c';
    ctx.fillStyle = '#0a1e22';
    ctx.fillRect(0, 0, 1080, 1620);
    const bg = ctx.createRadialGradient(540, 755, 0, 540, 755, 765);
    bg.addColorStop(0, 'rgb(55,108,90)');
    bg.addColorStop(1, 'rgb(10,30,34)');
    ctx.fillStyle = bg;
    ctx.beginPath();
    ctx.arc(540, 755, 765, 0, Math.PI * 2);
    ctx.fill();
    for (const s of BONUS_STARS) {
      ctx.fillStyle = s[3];
      ctx.beginPath();
      ctx.arc(s[0], s[1], s[2], 0, Math.PI * 2);
      ctx.fill();
    }
    ctx.strokeStyle = '#af9759';
    ctx.lineWidth = 2;
    for (const r of [412, 425]) {
      ctx.beginPath();
      ctx.arc(540, 759, r, 0, Math.PI * 2);
      ctx.stroke();
    }
    ctx.strokeStyle = gold;
    ctx.lineWidth = 2;
    for (let i = 0; i < 120; i++) {
      const a = Math.PI * i / 60;
      const r1 = 425, r2 = i % 5 === 0 ? 450 : 434;
      ctx.beginPath();
      ctx.moveTo(540 + r1 * Math.cos(a), 759 + r1 * Math.sin(a));
      ctx.lineTo(540 + r2 * Math.cos(a), 759 + r2 * Math.sin(a));
      ctx.stroke();
    }
    roundRectPath(ctx, 27, 27, 1026, 1566, 34);
    ctx.lineWidth = 3; ctx.strokeStyle = gold; ctx.stroke();
    roundRectPath(ctx, 40, 40, 1000, 1540, 34);
    ctx.lineWidth = 1; ctx.strokeStyle = gold; ctx.stroke();
    ctx.fillStyle = gold;
    for (const cx of [81, 999]) {
      for (const cy of [81, 1539]) {
        ctx.beginPath();
        ctx.moveTo(cx - 16, cy); ctx.lineTo(cx, cy - 21); ctx.lineTo(cx + 16, cy); ctx.lineTo(cx, cy + 21);
        ctx.closePath();
        ctx.fill();
      }
    }

    function bonusText(y, s, n, opts2) {
      const o = opts2 || {};
      const str = String(s);
      let size = n;
      let family = o.family || SANS;
      let weight = o.weight || '700';
      let style = o.style || '';
      setFont(ctx, style, weight, size, family);
      let w = ctx.measureText(str).width;
      while (w > (o.width || 940) && size > 12) {
        size -= 1;
        setFont(ctx, style, weight, size, family);
        w = ctx.measureText(str).width;
      }
      ctx.save();
      ctx.fillStyle = o.color || ivory;
      ctx.textAlign = 'center';
      ctx.textBaseline = 'middle';
      ctx.fillText(str, 540, y);
      ctx.restore();
    }

    const ZH_KAI = '"KaiTi","STKaiti","SimSun",serif';
    const EN_GEO = '"Georgia","Times New Roman",serif';
    bonusText(101, lang === 'en' ? 'CYBER BENJI    /    SECRET   00' : '赛 博 本 纪     ·     隐 藏 款    〇 〇', 34, { color: gold, width: 940 });
    if (lang === 'en') {
      bonusText(223, 'Chairfrog', 126, { family: EN_GEO, color: ivory, width: 940 });
      bonusText(337, 'The Two-Pixel Commander', 46, { color: mint, width: 940 });
    } else {
      bonusText(223, '蛙委员长', 146, { family: ZH_KAI, weight: '400', color: ivory, width: 940 });
      bonusText(337, '微 操 大 师   ·   蛙 中 正', 46, { color: mint, width: 940 });
    }

    // 裁出透明边并按 780x770 等比缩放，对应 bonus_card.py 的 LANCZOS thumbnail。
    let crop = null;
    try {
      const tmp = document.createElement('canvas');
      tmp.width = img.naturalWidth || img.width;
      tmp.height = img.naturalHeight || img.height;
      const tctx = tmp.getContext('2d');
      tctx.drawImage(img, 0, 0);
      const data = tctx.getImageData(0, 0, tmp.width, tmp.height).data;
      let minX = tmp.width, minY = tmp.height, maxX = 0, maxY = 0, found = false;
      for (let y = 0; y < tmp.height; y++) {
        for (let x = 0; x < tmp.width; x++) {
          if (data[(y * tmp.width + x) * 4 + 3] > 0) {
            found = true;
            if (x < minX) minX = x;
            if (x > maxX) maxX = x;
            if (y < minY) minY = y;
            if (y > maxY) maxY = y;
          }
        }
      }
      if (found) crop = { x: minX, y: minY, w: maxX - minX + 1, h: maxY - minY + 1 };
    } catch (e) { crop = null; }
    if (!crop) crop = { x: 0, y: 0, w: img.width, h: img.height };
    const ratio = Math.min(780 / crop.w, 770 / crop.h);
    const aw = crop.w * ratio, ah = crop.h * ratio;
    const ax = (1080 - aw) / 2;
    ctx.save();
    ctx.shadowColor = '#001317';
    ctx.shadowBlur = 25;
    ctx.shadowOffsetY = 27;
    ctx.imageSmoothingEnabled = true;
    ctx.imageSmoothingQuality = 'high';
    ctx.drawImage(img, crop.x, crop.y, crop.w, crop.h, ax, 412, aw, ah);
    ctx.restore();

    roundRectPath(ctx, 118, 1222, 844, 114, 18);
    ctx.fillStyle = red; ctx.fill();
    ctx.strokeStyle = gold; ctx.lineWidth = 3; ctx.stroke();
    if (lang === 'en') {
      bonusText(1279, '“Two pixels to the left.”', 69, { family: EN_GEO, color: ivory, width: 797 });
      bonusText(1410, 'He gave his staff free rein.', 53, { family: EN_GEO, weight: '400', color: ivory, width: 940 });
      bonusText(1484, 'Then he took the mouse.', 53, { family: EN_GEO, weight: '400', color: ivory, width: 940 });
    } else {
      bonusText(1279, '「往左挪两像素。」', 69, { family: ZH_KAI, weight: '400', color: ivory, width: 797 });
      bonusText(1410, '公好放权，事无巨细，', 53, { family: ZH_KAI, weight: '400', color: ivory, width: 940 });
      bonusText(1484, '皆亲授方略。', 53, { family: ZH_KAI, weight: '400', color: ivory, width: 940 });
    }
    return {
      key: 'chairfrog',
      lang: lang,
      width: 1080,
      height: 1620,
      dataUrl: canvas.toDataURL('image/png')
    };
  }

  function wrapText(ctx, text, maxWidth) {
    const paragraphs = String(text == null ? '' : text).split('\n');
    const lines = [];
    for (const para of paragraphs) {
      const words = para.split(/\s+/).filter(Boolean);
      if (!words.length) { lines.push(''); continue; }
      let line = '';
      for (const word of words) {
        const test = line ? line + ' ' + word : word;
        if (ctx.measureText(test).width <= maxWidth) {
          line = test;
        } else {
          if (line) lines.push(line);
          if (ctx.measureText(word).width > maxWidth) {
            let chunk = '';
            for (const ch of Array.from(word)) {
              if (chunk && ctx.measureText(chunk + ch).width > maxWidth) {
                lines.push(chunk);
                chunk = ch;
              } else chunk += ch;
            }
            line = chunk;
          } else line = word;
        }
      }
      if (line) lines.push(line);
    }
    return lines.length ? lines : [''];
  }

  async function renderProfileCard(opts) {
    const card = await renderCardCanvas(Object.assign({}, opts, { lang: 'en' }));
    const canvas = document.createElement('canvas');
    canvas.width = 1200;
    canvas.height = 840;
    const ctx = canvas.getContext('2d');
    ctx.fillStyle = '#0b0b1e';
    ctx.fillRect(0, 0, 1200, 840);
    ctx.imageSmoothingEnabled = true;
    ctx.imageSmoothingQuality = 'high';
    ctx.drawImage(card, 64, 60, 480, 720);

    const x = 597.6, width = 538.4;
    const smallFont = fontString('', '', 16.8, EN_SANS);
    const h2Style = { style: '', weight: '700', size: 42, family: EN_SERIF, lineHeight: 1.13, color: '#ffe0a6' };
    const bodyStyle = { style: '', weight: '400', size: 21, family: EN_SANS, lineHeight: 1.56, color: '#f1ebf4' };
    const strongStyle = { style: 'italic', weight: '400', size: 22.47, family: EN_SERIF, lineHeight: 1.56, color: '#ebc583' };
    const quoteStyle = { style: '', weight: '400', size: 27.09, family: EN_SERIF, lineHeight: 1.32, color: '#ffe0a6' };
    const footStyle = { style: '', weight: '400', size: 17.85, family: EN_SANS, lineHeight: 1.56, color: '#b6d6ee' };

    setFont(ctx, '', '', 16.8, EN_SANS);
    const smallText = String(opts.small || '');
    const h2Lines = (function () {
      setFont(ctx, h2Style.style, h2Style.weight, h2Style.size, h2Style.family);
      return wrapText(ctx, opts.alias || '', width);
    })();
    setFont(ctx, bodyStyle.style, bodyStyle.weight, bodyStyle.size, bodyStyle.family);
    const profLines = wrapText(ctx, opts.profile || '', width);
    setFont(ctx, quoteStyle.style, quoteStyle.weight, quoteStyle.size, quoteStyle.family);
    const quoteLines = wrapText(ctx, '“' + (opts.quote || '') + '”', width - 4);
    setFont(ctx, footStyle.style, footStyle.weight, footStyle.size, footStyle.family);
    const tagLines = wrapText(ctx, opts.tags || '', width);

    const smallH = 26.21;
    const h2H = h2Lines.length * 42 * 1.13 + 16;
    const strongH = 22.47 * 1.56;
    const profH = profLines.length * 21 * 1.56;
    const quoteTextH = quoteLines.length * 27.09 * 1.32;
    const quoteH = quoteTextH + 32 + 2;
    const footH = tagLines.length * 17.85 * 1.56;
    const total = smallH + h2H + strongH + 21 + profH + 22 + quoteH + 22 + footH;
    let y = Math.max(24, (840 - total) / 2);

    setFont(ctx, '', '', 16.8, EN_SANS);
    ctx.fillStyle = '#bdb9d2'; ctx.textAlign = 'left'; ctx.textBaseline = 'middle';
    ctx.fillText(smallText, x, y + smallH / 2);
    y += smallH;

    y += 8;
    setFont(ctx, h2Style.style, h2Style.weight, h2Style.size, h2Style.family);
    ctx.fillStyle = h2Style.color;
    for (const line of h2Lines) {
      ctx.fillText(line, x, y + 42 * 1.13 / 2);
      y += 42 * 1.13;
    }
    y += 8;

    setFont(ctx, strongStyle.style, strongStyle.weight, strongStyle.size, strongStyle.family);
    ctx.fillStyle = strongStyle.color;
    ctx.fillText(opts.honor || '', x, y + strongH / 2);
    y += strongH + 21;

    setFont(ctx, bodyStyle.style, bodyStyle.weight, bodyStyle.size, bodyStyle.family);
    ctx.fillStyle = bodyStyle.color;
    for (const line of profLines) {
      ctx.fillText(line, x, y + 21 * 1.56 / 2);
      y += 21 * 1.56;
    }
    y += 22;

    ctx.strokeStyle = '#524863'; ctx.lineWidth = 1;
    ctx.beginPath(); ctx.moveTo(x, y); ctx.lineTo(x + width, y); ctx.stroke();
    y += 16;
    setFont(ctx, quoteStyle.style, quoteStyle.weight, quoteStyle.size, quoteStyle.family);
    ctx.fillStyle = quoteStyle.color;
    for (const line of quoteLines) {
      ctx.fillText(line, x + 2, y + 27.09 * 1.32 / 2);
      y += 27.09 * 1.32;
    }
    y += 16;
    ctx.strokeStyle = '#524863'; ctx.lineWidth = 1;
    ctx.beginPath(); ctx.moveTo(x, y); ctx.lineTo(x + width, y); ctx.stroke();
    y += 22;

    setFont(ctx, footStyle.style, footStyle.weight, footStyle.size, footStyle.family);
    ctx.fillStyle = footStyle.color;
    for (const line of tagLines) {
      ctx.fillText(line, x, y + 17.85 * 1.56 / 2);
      y += 17.85 * 1.56;
    }
    return { width: 1200, height: 840, dataUrl: canvas.toDataURL('image/png') };
  }

  window.BenjiCards = {
    ensureArt: ensureArt,
    getArt: function (key) { return hasArt(key) ? ART[key] : ''; },
    hasArt: hasArt,
    setArtBase: setArtBase,
    renderCard: renderCard,
    renderBonusCard: renderBonusCard,
    renderProfileCard: renderProfileCard
  };
})();
