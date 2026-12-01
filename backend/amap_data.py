"""高德 POI 补充数据（本地化存储，运行时直接读取，无需联网）。

- GEO: 资源地理信息 {resource_id: {address, lng, lat, tel, poi_id, matched_name}}
- NEW_RESOURCES: 新增景点的完整资源数据（含地理字段）
- ALL_RESOURCES: 现有 DEFAULT_RESOURCES + 新增，均补齐地理字段
"""

from __future__ import annotations

from resources_data import DEFAULT_RESOURCES

GEO = {
  "res_beijing_gugong": {
    "address": "景山前街4号",
    "lng": "116.397029",
    "lat": "39.917839",
    "tel": "4009501925",
    "poi_id": "B000A8UIN8",
    "matched_name": "故宫博物院"
  },
  "res_beijing_tiantan": {
    "address": "天坛东里甲1号",
    "lng": "116.410829",
    "lat": "39.881913",
    "tel": [],
    "poi_id": "B000A81CB2",
    "matched_name": "天坛公园"
  },
  "res_beijing_nanluoguxiang": {
    "address": "交道口街道南大街(南锣鼓巷地铁站E西北口旁)",
    "lng": "116.402394",
    "lat": "39.937182",
    "tel": "15501256033",
    "poi_id": "B0FFFAH7I9",
    "matched_name": "南锣鼓巷"
  },
  "res_beijing_jingtailan": {
    "address": "北京市永定门外街道安乐林路10号景泰蓝博物馆",
    "lng": "116.413095",
    "lat": "39.864045",
    "tel": "010-67211677;4009658988",
    "poi_id": "B0FFFCM1GT",
    "matched_name": "景泰蓝艺术博物馆"
  },
  "res_beijing_jingju": {
    "address": "虎坊路3号(虎坊桥路口西南)",
    "lng": "116.384032",
    "lat": "39.888900",
    "tel": "010-56533456",
    "poi_id": "B000A7ZHC6",
    "matched_name": "北京湖广会馆"
  },
  "res_beijing_tuerye": {
    "address": "北京市区",
    "lng": "116.407400",
    "lat": "39.904200",
    "tel": "",
    "poi_id": "",
    "matched_name": ""
  },
  "res_qingdao_zhanqiao": {
    "address": "太平路12号(青岛站地铁站G口步行320米)",
    "lng": "120.319300",
    "lat": "36.061736",
    "tel": "0532-82884548",
    "poi_id": "B0FFG19SSX",
    "matched_name": "栈桥景区"
  },
  "res_qingdao_pijiu": {
    "address": "登州路56-1",
    "lng": "120.347318",
    "lat": "36.079106",
    "tel": [],
    "poi_id": "B021401A45",
    "matched_name": "青岛啤酒博物馆"
  },
  "res_qingdao_jimo": {
    "address": "东关街",
    "lng": "120.467939",
    "lat": "36.388494",
    "tel": "4000676688",
    "poi_id": "B0FFG6QDBM",
    "matched_name": "即墨古城"
  },
  "res_qingdao_laoshan": {
    "address": "崂山景区旅游专用路",
    "lng": "120.618274",
    "lat": "36.184922",
    "tel": "0532-96616",
    "poi_id": "B021407PX0",
    "matched_name": "崂山风景区"
  },
  "res_shanghai_waibaiduqiao": {
    "address": "中山东一路",
    "lng": "121.492127",
    "lat": "31.233516",
    "tel": [],
    "poi_id": "B00155FXB3",
    "matched_name": "外滩"
  },
  "res_shanghai_guxiu": {
    "address": "上海市区",
    "lng": "121.473700",
    "lat": "31.230400",
    "tel": "",
    "poi_id": "",
    "matched_name": ""
  },
  "res_shanghai_nanxiang": {
    "address": "豫园路87号(豫园地铁站7号口步行470米)",
    "lng": "121.491510",
    "lat": "31.226577",
    "tel": "021-63265265;021-63554206",
    "poi_id": "B00155IMN4",
    "matched_name": "南翔馒头店(城隍庙店)"
  },
  "res_hangzhou_xihu": {
    "address": "西湖街道龙井路1号",
    "lng": "120.121358",
    "lat": "30.222692",
    "tel": "0571-87179617",
    "poi_id": "B023B13L9M",
    "matched_name": "杭州西湖风景名胜区"
  },
  "res_hangzhou_longjing": {
    "address": "27B路",
    "lng": "120.106641",
    "lat": "30.218168",
    "tel": [],
    "poi_id": "BV10389423",
    "matched_name": "龙井村(公交站)"
  },
  "res_hangzhou_wangxingji": {
    "address": "长板巷118号(潮王路地铁站B口步行50米)",
    "lng": "120.158167",
    "lat": "30.291046",
    "tel": "0571-86519380;0571-88383789",
    "poi_id": "B0FFG4E4LS",
    "matched_name": "杭州王星记扇业有限公司"
  },
  "res_guangzhou_zhujiang": {
    "address": "沿江中路200号省总工会对面(解放桥西侧100米处)",
    "lng": "113.271155",
    "lat": "23.114704",
    "tel": "020-81977875;020-81775082",
    "poi_id": "B00141QXU2",
    "matched_name": "珠江夜游(天字码头)"
  },
  "res_guangzhou_guangxiu": {
    "address": "广州市区",
    "lng": "113.264400",
    "lat": "23.129100",
    "tel": "",
    "poi_id": "",
    "matched_name": ""
  },
  "res_guangzhou_yueju": {
    "address": "东风东路703号(区庄地铁站B2口步行340米)",
    "lng": "113.295987",
    "lat": "23.131547",
    "tel": "020-87776511",
    "poi_id": "B0FFG8J25E",
    "matched_name": "广东粤剧院"
  },
  "res_changsha_juzizhou": {
    "address": "橘子洲头2号",
    "lng": "112.963081",
    "lat": "28.196505",
    "tel": "0731-88882152",
    "poi_id": "B02DB05Z1Q",
    "matched_name": "橘子洲风景名胜区"
  },
  "res_changsha_xiangxiu": {
    "address": "车站北路39号",
    "lng": "113.009827",
    "lat": "28.198609",
    "tel": "0731-82291821;0731-82291061",
    "poi_id": "B02DB03F24",
    "matched_name": "湖南湘绣博物馆(湖南省湘绣研究所)"
  },
  "res_changsha_tongguan": {
    "address": "湘江大道",
    "lng": "112.832865",
    "lat": "28.419991",
    "tel": "0731-88403667;0731-88403998",
    "poi_id": "B0FFFE8JKP",
    "matched_name": "长沙铜官窑国家考古遗址公园"
  },
  "res_chengdu_kuanzhai": {
    "address": "少城街道金河路口宽窄巷子",
    "lng": "104.053307",
    "lat": "30.663869",
    "tel": "028-86124258;028-86154758;028-86259233",
    "poi_id": "B001C7YCM4",
    "matched_name": "宽窄巷子景区"
  },
  "res_chengdu_shuxiu": {
    "address": "草堂东路18号锦绣工场古玩城3号楼",
    "lng": "104.037045",
    "lat": "30.657296",
    "tel": "028-87337990",
    "poi_id": "B001C80EYV",
    "matched_name": "成都蜀锦织绣博物馆"
  },
  "res_chengdu_bianlian": {
    "address": "琴台路73号文化公园东门(通惠门地铁站E口步行400米)",
    "lng": "104.045767",
    "lat": "30.660299",
    "tel": "028-66113699;028-86111025;028-87764530",
    "poi_id": "B001C7WA8H",
    "matched_name": "蜀风雅韵"
  },
  "res_chengdu_tanghua": {
    "address": "成都市区",
    "lng": "104.066800",
    "lat": "30.572800",
    "tel": "",
    "poi_id": "",
    "matched_name": ""
  },
  "res_chongqing_hongyadong": {
    "address": "嘉陵江滨江路88号(小什字地铁站9号口步行430米)",
    "lng": "106.579027",
    "lat": "29.562204",
    "tel": "023-63039995;023-63039999",
    "poi_id": "B0FFG8V7SH",
    "matched_name": "洪崖洞民俗风貌区"
  },
  "res_chongqing_rongchang": {
    "address": "安富镇陶都西路",
    "lng": "105.466341",
    "lat": "29.362135",
    "tel": "023-46322255",
    "poi_id": "B00178VRR0",
    "matched_name": "荣昌陶博物馆"
  },
  "res_chongqing_huoguo": {
    "address": "重庆市区",
    "lng": "106.551600",
    "lat": "29.563000",
    "tel": "",
    "poi_id": "",
    "matched_name": ""
  },
  "res_nanjing_yunjin": {
    "address": "茶亭东街240号",
    "lng": "118.744814",
    "lat": "32.036390",
    "tel": "025-86611377;025-86518580",
    "poi_id": "B00190682O",
    "matched_name": "中国南京云锦博物馆"
  },
  "res_nanjing_qinhuai": {
    "address": "平江府路80-1(夫子庙地铁站2号口步行170米)",
    "lng": "118.788972",
    "lat": "32.020699",
    "tel": "025-52209788",
    "poi_id": "B00191437W",
    "matched_name": "夫子庙秦淮风光带"
  },
  "res_nanjing_fuzimiao": {
    "address": "贡院街152号",
    "lng": "118.788899",
    "lat": "32.020660",
    "tel": "025-52209788",
    "poi_id": "B00190ANHZ",
    "matched_name": "南京夫子庙"
  },
  "res_xian_qinqiang": {
    "address": "西一路282号(近案板街)",
    "lng": "108.948897",
    "lat": "34.261453",
    "tel": "029-87326712;15991610011",
    "poi_id": "B001D041LV",
    "matched_name": "西安易俗社"
  },
  "res_xian_piying": {
    "address": "西安市区",
    "lng": "108.939800",
    "lat": "34.341600",
    "tel": "",
    "poi_id": "",
    "matched_name": ""
  },
  "res_xian_yangrou": {
    "address": "西安市区",
    "lng": "108.939800",
    "lat": "34.341600",
    "tel": "",
    "poi_id": "",
    "matched_name": ""
  },
  "res_suzhou_suxiu": {
    "address": "景德路272号(近儿童医院)",
    "lng": "120.613596",
    "lat": "31.310293",
    "tel": "0512-65113219",
    "poi_id": "B020006Q6E",
    "matched_name": "苏州刺绣研究所(景德路)"
  },
  "res_suzhou_kunqu": {
    "address": "校场桥路9号",
    "lng": "120.614747",
    "lat": "31.325107",
    "tel": "0512-69165635;0512-69165636",
    "poi_id": "B02001H66L",
    "matched_name": "江苏省苏州昆剧院"
  },
  "res_suzhou_yuanlin": {
    "address": "东北街178号",
    "lng": "120.629211",
    "lat": "31.324194",
    "tel": [],
    "poi_id": "B020001R2Q",
    "matched_name": "拙政园"
  },
  "res_quanzhou_muou": {
    "address": "泉州木偶剧院(泉州锦绣庄民间艺术园南)",
    "lng": "118.593530",
    "lat": "24.933578",
    "tel": "4001667666",
    "poi_id": "B0FFG0HWPE",
    "matched_name": "泉州市提线木偶戏保护传承中心"
  },
  "res_quanzhou_zanhua": {
    "address": "海华路767号",
    "lng": "118.652257",
    "lat": "24.855388",
    "tel": "15559536333",
    "poi_id": "B0H2P7QZPV",
    "matched_name": "蟳埔村蚵壳厝"
  },
  "res_amap_54c860d566": {
    "address": "G6京藏高速",
    "lng": "116.016802",
    "lat": "40.356188",
    "tel": "010-69122222",
    "poi_id": "B000A45467",
    "matched_name": "八达岭长城"
  },
  "res_amap_2add33747a": {
    "address": "新建宫门路19号",
    "lng": "116.275179",
    "lat": "39.999617",
    "tel": "010-62881144",
    "poi_id": "B000A7O1CU",
    "matched_name": "颐和园"
  },
  "res_amap_a9944d8e0d": {
    "address": "清华西路28号",
    "lng": "116.300875",
    "lat": "40.006502",
    "tel": "010-62543673",
    "poi_id": "B000A16E89",
    "matched_name": "圆明园遗址公园"
  },
  "res_amap_a549b72664": {
    "address": "前海西街17号",
    "lng": "116.386315",
    "lat": "39.937222",
    "tel": "010-83288149",
    "poi_id": "B000A645D9",
    "matched_name": "恭王府博物馆"
  },
  "res_amap_87dfaeaa8e": {
    "address": "景山西街44号",
    "lng": "116.396551",
    "lat": "39.925875",
    "tel": "010-64038098",
    "poi_id": "B000A7I1OL",
    "matched_name": "景山公园"
  },
  "res_amap_618094c560": {
    "address": "国家体育场南路1号奥林匹克公园",
    "lng": "116.395784",
    "lat": "39.993330",
    "tel": "010-84373008",
    "poi_id": "B000A7GWO5",
    "matched_name": "国家体育场"
  },
  "res_amap_5e714ed65e": {
    "address": "福佑路168号",
    "lng": "121.492497",
    "lat": "31.227714",
    "tel": "021-63260830",
    "poi_id": "B00155MF55",
    "matched_name": "上海豫园"
  },
  "res_amap_edd17964a9": {
    "address": "世纪大道1号(陆家嘴地铁站1号入口步行220米)",
    "lng": "121.499718",
    "lat": "31.239703",
    "tel": "021-58791888",
    "poi_id": "B00150F6D6",
    "matched_name": "东方明珠广播电视塔"
  },
  "res_amap_90b08b558a": {
    "address": "人民大道201号",
    "lng": "121.475480",
    "lat": "31.228231",
    "tel": "021-63723500",
    "poi_id": "B001535BBC",
    "matched_name": "上海博物馆(人民广场馆)"
  },
  "res_amap_6ed98e23a0": {
    "address": "泰康路210号(打浦桥地铁站1号口旁)",
    "lng": "121.468662",
    "lat": "31.208197",
    "tel": "13524529687",
    "poi_id": "B00155HO6Y",
    "matched_name": "上海田子坊"
  },
  "res_amap_eb0da2c975": {
    "address": "徐汇区",
    "lng": "121.440627",
    "lat": "31.209252",
    "tel": [],
    "poi_id": "B0IA3PHRXP",
    "matched_name": "武康路"
  },
  "res_amap_8ff4e44275": {
    "address": "阅江西路222号",
    "lng": "113.324521",
    "lat": "23.106428",
    "tel": "020-89338222",
    "poi_id": "B00140WBI1",
    "matched_name": "广州塔"
  },
  "res_amap_855e6efa43": {
    "address": "广园中路801号",
    "lng": "113.297041",
    "lat": "23.180245",
    "tel": "020-37222222",
    "poi_id": "B0014014AD",
    "matched_name": "广州市白云山风景名胜区"
  },
  "res_amap_35c4b115fd": {
    "address": "1号线;8号线",
    "lng": "113.246439",
    "lat": "23.125727",
    "tel": "020-66398122;020-96891",
    "poi_id": "BV10015239",
    "matched_name": "陈家祠(地铁站)"
  },
  "res_amap_c7f1d0964d": {
    "address": "荔湾区",
    "lng": "113.244450",
    "lat": "23.107810",
    "tel": [],
    "poi_id": "B00140NZ25",
    "matched_name": "沙面岛"
  },
  "res_amap_7c7d10fb41": {
    "address": "解放北路988号",
    "lng": "113.265561",
    "lat": "23.140096",
    "tel": "020-86661950",
    "poi_id": "B00140BNNF",
    "matched_name": "越秀公园"
  },
  "res_amap_70b3b23d69": {
    "address": "法云弄1号",
    "lng": "120.101406",
    "lat": "30.240826",
    "tel": [],
    "poi_id": "B023B02842",
    "matched_name": "灵隐寺"
  },
  "res_amap_f49e25e051": {
    "address": "南山路15号",
    "lng": "120.148849",
    "lat": "30.230934",
    "tel": "0571-87982111",
    "poi_id": "B023B09LKR",
    "matched_name": "雷峰塔景区"
  },
  "res_amap_88b8eb19a3": {
    "address": "天目山路518号西溪国家湿地公园(西北角)",
    "lng": "120.049486",
    "lat": "30.265452",
    "tel": [],
    "poi_id": "B0MUM5VSRP",
    "matched_name": "西溪湿地·洪园奇妙游"
  },
  "res_amap_fc3490738c": {
    "address": "千岛湖镇",
    "lng": "119.055172",
    "lat": "29.545082",
    "tel": "0571-64816244",
    "poi_id": "B0FFFYF0GP",
    "matched_name": "千岛湖风景区"
  },
  "res_amap_c1ca37888e": {
    "address": "公园路",
    "lng": "103.610529",
    "lat": "31.003363",
    "tel": "028-96526",
    "poi_id": "B001C06PA9",
    "matched_name": "都江堰景区"
  },
  "res_amap_4d13d37920": {
    "address": "熊猫大道1375号",
    "lng": "104.138176",
    "lat": "30.740573",
    "tel": "028-83510033",
    "poi_id": "B001C7WE5S",
    "matched_name": "成都大熊猫繁育研究基地"
  },
  "res_amap_8c4b2627eb": {
    "address": "武侯祠大街231号",
    "lng": "104.047992",
    "lat": "30.646168",
    "tel": "028-85535951",
    "poi_id": "B001C07VJ2",
    "matched_name": "成都武侯祠博物馆"
  },
  "res_amap_c954d333a0": {
    "address": "青华路37号",
    "lng": "104.028514",
    "lat": "30.660153",
    "tel": "028-68921800;028-87345202;028-87327392",
    "poi_id": "B001C06EMZ",
    "matched_name": "成都杜甫草堂博物馆"
  },
  "res_amap_6b1678da99": {
    "address": "一环路西二段9号(青羊宫地铁站C口向后步行90米)",
    "lng": "104.042609",
    "lat": "30.661542",
    "tel": "028-87766584",
    "poi_id": "B001C04CFE",
    "matched_name": "青羊宫"
  },
  "res_amap_9b15fc456e": {
    "address": "武胜关支路10号",
    "lng": "120.350903",
    "lat": "36.053625",
    "tel": "0532-82870565",
    "poi_id": "B0214024B4",
    "matched_name": "八大关风景区"
  },
  "res_amap_ac603bff8f": {
    "address": "崂山景区旅游专用路",
    "lng": "120.618274",
    "lat": "36.184922",
    "tel": "0532-96616",
    "poi_id": "B021407PX0",
    "matched_name": "崂山风景区"
  },
  "res_amap_be7761cf9d": {
    "address": "东海西路(五四广场地铁站C口步行170米)",
    "lng": "120.384576",
    "lat": "36.062740",
    "tel": "0532-81896299",
    "poi_id": "B021402991",
    "matched_name": "五四广场"
  },
  "res_amap_652ab29f62": {
    "address": "市南区",
    "lng": "120.323664",
    "lat": "36.053274",
    "tel": [],
    "poi_id": "B0HDXZA41V",
    "matched_name": "小青岛"
  },
  "res_amap_e460003971": {
    "address": "澳门路121号青岛奥林匹克帆船中心内",
    "lng": "120.391002",
    "lat": "36.057405",
    "tel": "0532-66562015;0532-82828998",
    "poi_id": "B02140YT1S",
    "matched_name": "中国青岛奥帆中心奥运火炬"
  },
  "res_amap_1144da99af": {
    "address": "登高路58号",
    "lng": "112.936104",
    "lat": "28.183601",
    "tel": "0731-88825011",
    "poi_id": "B0FFG0BPT6",
    "matched_name": "岳麓山风景名胜区"
  },
  "res_amap_c8d72ab285": {
    "address": "东风路50号",
    "lng": "112.993499",
    "lat": "28.211876",
    "tel": "0731-84415833;0731-84475933",
    "poi_id": "B02DB00018",
    "matched_name": "湖南省博物馆"
  },
  "res_amap_7ad48740ed": {
    "address": "解放西路449号(湘江中路地铁站2A口步行240米)",
    "lng": "112.972071",
    "lat": "28.193573",
    "tel": [],
    "poi_id": "B0FFF2FZC7",
    "matched_name": "太平老街历史文化街区"
  },
  "res_amap_0e9c4c8a4d": {
    "address": "天心路17号",
    "lng": "112.981861",
    "lat": "28.184754",
    "tel": "0731-85829982;0731-85155379;0731-83978268",
    "poi_id": "B02DB03ZUX",
    "matched_name": "天心阁"
  },
  "res_amap_df583a8dfb": {
    "address": "园林路23号",
    "lng": "120.629095",
    "lat": "31.321068",
    "tel": "0512-67773263",
    "poi_id": "B020001B0C",
    "matched_name": "狮子林"
  },
  "res_amap_ac5275f60f": {
    "address": "阊门外留园路338号",
    "lng": "120.592260",
    "lat": "31.315369",
    "tel": "0512-962015",
    "poi_id": "B02000IFFA",
    "matched_name": "留园"
  },
  "res_amap_662d719b01": {
    "address": "虎丘山门内8号",
    "lng": "120.580016",
    "lat": "31.334584",
    "tel": "0512-65323488",
    "poi_id": "B020001DMQ",
    "matched_name": "虎丘山风景区"
  },
  "res_amap_25d6e540ca": {
    "address": "白塔东路65号",
    "lng": "120.634556",
    "lat": "31.313969",
    "tel": "0512-69163907",
    "poi_id": "B0FFG6OTD5",
    "matched_name": "平江路"
  },
  "res_amap_5f2bffebc2": {
    "address": "周庄镇全福路43号",
    "lng": "120.850910",
    "lat": "31.114744",
    "tel": "4008282900",
    "poi_id": "B02000IQJS",
    "matched_name": "周庄古镇"
  },
  "res_amap_adf730f2c1": {
    "address": "磁南街1号",
    "lng": "106.449705",
    "lat": "29.581184",
    "tel": "023-65322661",
    "poi_id": "B00170IFE4",
    "matched_name": "磁器口古镇"
  },
  "res_amap_ac8fda2b73": {
    "address": "重庆市解放碑街道新华路151号(小什字地铁站5B口旁)上新街4号重庆长江索道",
    "lng": "106.582889",
    "lat": "29.557845",
    "tel": "023-68816888",
    "poi_id": "B0FFKC768W",
    "matched_name": "重庆长江索道北站"
  },
  "res_amap_f6ca2c639b": {
    "address": "民族路177号",
    "lng": "106.575329",
    "lat": "29.557253",
    "tel": [],
    "poi_id": "B0FFG33I2E",
    "matched_name": "解放碑步行街"
  },
  "res_amap_4270dae7ea": {
    "address": "南山风景区内",
    "lng": "106.602505",
    "lat": "29.545316",
    "tel": "023-62467710",
    "poi_id": "B0FFGAMI8G",
    "matched_name": "南山一棵树景区"
  },
  "res_amap_b42589a5c0": {
    "address": "秦陵北路",
    "lng": "109.281960",
    "lat": "34.386214",
    "tel": "029-81399001;029-81399127",
    "poi_id": "B0FFGXMLTU",
    "matched_name": "秦始皇兵马俑博物馆"
  },
  "res_amap_143c4cdd0e": {
    "address": "慈恩路1号大慈恩寺内",
    "lng": "108.964176",
    "lat": "34.218229",
    "tel": "029-85521890",
    "poi_id": "B001D023F0",
    "matched_name": "大雁塔"
  },
  "res_amap_06d3e8199a": {
    "address": "南大街2号",
    "lng": "108.948183",
    "lat": "34.275900",
    "tel": "4008313555;029-87272792",
    "poi_id": "B001D0WP6V",
    "matched_name": "西安城墙"
  },
  "res_amap_3227e725cd": {
    "address": "华清路38号",
    "lng": "109.215759",
    "lat": "34.356728",
    "tel": "029-83812003",
    "poi_id": "B001D006F1",
    "matched_name": "华清宫"
  },
  "res_amap_dca7b237cd": {
    "address": "西安地铁2号线钟楼站C出口正对面",
    "lng": "108.947030",
    "lat": "34.259430",
    "tel": [],
    "poi_id": "B001D09TAA",
    "matched_name": "西安钟楼"
  },
  "res_amap_1ba884729f": {
    "address": "石象路7号",
    "lng": "118.854097",
    "lat": "32.054508",
    "tel": "025-85769047",
    "poi_id": "B0FFHVEECG",
    "matched_name": "中山陵景区"
  },
  "res_amap_9743eba0d9": {
    "address": "中山东路321号",
    "lng": "118.825064",
    "lat": "32.040802",
    "tel": "025-84807923",
    "poi_id": "B001907TGR",
    "matched_name": "南京博物院"
  },
  "res_amap_fd36fcea5a": {
    "address": "长江路292号",
    "lng": "118.797398",
    "lat": "32.044228",
    "tel": "025-84578716;025-84578888",
    "poi_id": "B00190BMRC",
    "matched_name": "总统府"
  },
  "res_amap_d65614fcd2": {
    "address": "鸡鸣寺路1号钟山风景名胜区玄武湖景区内西南侧",
    "lng": "118.795246",
    "lat": "32.061061",
    "tel": "025-57715595",
    "poi_id": "B0FFH62KNA",
    "matched_name": "古鸡鸣寺"
  },
  "res_amap_beaf6e7aee": {
    "address": "西街176号",
    "lng": "118.585519",
    "lat": "24.914168",
    "tel": "0595-22382582",
    "poi_id": "B0253016EC",
    "matched_name": "泉州大开元寺"
  },
  "res_amap_0fdac873d6": {
    "address": "泉山路",
    "lng": "118.610818",
    "lat": "24.942414",
    "tel": "0595-22777675",
    "poi_id": "B0253012I0",
    "matched_name": "清源山国家重点风景名胜区"
  },
  "res_amap_5c5cd9d970": {
    "address": [],
    "lng": "118.682668",
    "lat": "24.954189",
    "tel": [],
    "poi_id": "B0253008FA",
    "matched_name": "洛阳桥"
  },
  "res_amap_fd49880833": {
    "address": "丰泽区",
    "lng": "118.579473",
    "lat": "24.921578",
    "tel": [],
    "poi_id": "B0IA3AQPUL",
    "matched_name": "西街"
  }
}

NEW_RESOURCES = [
  {
    "resource_id": "res_amap_54c860d566",
    "city": "北京",
    "title": "八达岭长城",
    "category": "景点",
    "summary": "明长城精华段，世界文化遗产。",
    "cover_url": "/static/img/res_amap_54c860d566.jpg",
    "price_from": 40,
    "duration_minutes": 180,
    "rating": 4.8,
    "tags": [
      "历史",
      "地标",
      "建筑"
    ],
    "heat": 98,
    "booking_url": "https://www.baidu.com/s?wd=北京%20八达岭长城%20门票",
    "address": "G6京藏高速",
    "lng": "116.016802",
    "lat": "40.356188",
    "tel": "010-69122222",
    "poi_id": "B000A45467"
  },
  {
    "resource_id": "res_amap_2add33747a",
    "city": "北京",
    "title": "颐和园",
    "category": "公园",
    "summary": "清代皇家园林，昆明湖与万寿山。",
    "cover_url": "/static/img/res_amap_2add33747a.jpg",
    "price_from": 30,
    "duration_minutes": 180,
    "rating": 4.8,
    "tags": [
      "园林",
      "历史",
      "自然"
    ],
    "heat": 95,
    "booking_url": "https://www.baidu.com/s?wd=北京%20颐和园%20门票",
    "address": "新建宫门路19号",
    "lng": "116.275179",
    "lat": "39.999617",
    "tel": "010-62881144",
    "poi_id": "B000A7O1CU"
  },
  {
    "resource_id": "res_amap_a9944d8e0d",
    "city": "北京",
    "title": "圆明园",
    "category": "公园",
    "summary": "清代皇家园林遗址，历史教育胜地。",
    "cover_url": "/static/img/res_amap_a9944d8e0d.jpg",
    "price_from": 25,
    "duration_minutes": 150,
    "rating": 4.6,
    "tags": [
      "历史",
      "园林"
    ],
    "heat": 88,
    "booking_url": "https://www.baidu.com/s?wd=北京%20圆明园%20门票",
    "address": "清华西路28号",
    "lng": "116.300875",
    "lat": "40.006502",
    "tel": "010-62543673",
    "poi_id": "B000A16E89"
  },
  {
    "resource_id": "res_amap_a549b72664",
    "city": "北京",
    "title": "恭王府",
    "category": "景点",
    "summary": "清代王府建筑群，和珅旧宅。",
    "cover_url": "/static/img/res_amap_a549b72664.jpg",
    "price_from": 40,
    "duration_minutes": 120,
    "rating": 4.7,
    "tags": [
      "历史",
      "建筑"
    ],
    "heat": 86,
    "booking_url": "https://www.baidu.com/s?wd=北京%20恭王府%20门票",
    "address": "前海西街17号",
    "lng": "116.386315",
    "lat": "39.937222",
    "tel": "010-83288149",
    "poi_id": "B000A645D9"
  },
  {
    "resource_id": "res_amap_87dfaeaa8e",
    "city": "北京",
    "title": "景山公园",
    "category": "公园",
    "summary": "俯瞰故宫全景的最佳制高点。",
    "cover_url": "/static/img/res_amap_87dfaeaa8e.jpg",
    "price_from": 2,
    "duration_minutes": 90,
    "rating": 4.6,
    "tags": [
      "公园",
      "自然",
      "地标"
    ],
    "heat": 82,
    "booking_url": "https://www.baidu.com/s?wd=北京%20景山公园%20门票",
    "address": "景山西街44号",
    "lng": "116.396551",
    "lat": "39.925875",
    "tel": "010-64038098",
    "poi_id": "B000A7I1OL"
  },
  {
    "resource_id": "res_amap_618094c560",
    "city": "北京",
    "title": "国家体育场(鸟巢)",
    "category": "景点",
    "summary": "北京奥运主体育场，现代地标。",
    "cover_url": "/static/img/res_amap_618094c560.jpg",
    "price_from": 50,
    "duration_minutes": 120,
    "rating": 4.6,
    "tags": [
      "地标",
      "建筑"
    ],
    "heat": 84,
    "booking_url": "https://www.baidu.com/s?wd=北京%20国家体育场(鸟巢)%20门票",
    "address": "国家体育场南路1号奥林匹克公园",
    "lng": "116.395784",
    "lat": "39.993330",
    "tel": "010-84373008",
    "poi_id": "B000A7GWO5"
  },
  {
    "resource_id": "res_amap_5e714ed65e",
    "city": "上海",
    "title": "豫园",
    "category": "景点",
    "summary": "江南古典园林，毗邻城隍庙商圈。",
    "cover_url": "/static/img/res_amap_5e714ed65e.jpg",
    "price_from": 40,
    "duration_minutes": 120,
    "rating": 4.7,
    "tags": [
      "园林",
      "历史"
    ],
    "heat": 90,
    "booking_url": "https://www.baidu.com/s?wd=上海%20豫园%20门票",
    "address": "福佑路168号",
    "lng": "121.492497",
    "lat": "31.227714",
    "tel": "021-63260830",
    "poi_id": "B00155MF55"
  },
  {
    "resource_id": "res_amap_edd17964a9",
    "city": "上海",
    "title": "东方明珠",
    "category": "景点",
    "summary": "陆家嘴电视塔地标，俯瞰浦江。",
    "cover_url": "/static/img/res_amap_edd17964a9.jpg",
    "price_from": 180,
    "duration_minutes": 120,
    "rating": 4.6,
    "tags": [
      "地标",
      "夜景"
    ],
    "heat": 90,
    "booking_url": "https://www.baidu.com/s?wd=上海%20东方明珠%20门票",
    "address": "世纪大道1号(陆家嘴地铁站1号入口步行220米)",
    "lng": "121.499718",
    "lat": "31.239703",
    "tel": "021-58791888",
    "poi_id": "B00150F6D6"
  },
  {
    "resource_id": "res_amap_90b08b558a",
    "city": "上海",
    "title": "上海博物馆",
    "category": "博物馆",
    "summary": "青铜器与书画收藏重镇。",
    "cover_url": "/static/img/res_amap_90b08b558a.jpg",
    "price_from": 0,
    "duration_minutes": 150,
    "rating": 4.8,
    "tags": [
      "博物馆",
      "历史"
    ],
    "heat": 92,
    "booking_url": "https://www.baidu.com/s?wd=上海%20上海博物馆%20门票",
    "address": "人民大道201号",
    "lng": "121.475480",
    "lat": "31.228231",
    "tel": "021-63723500",
    "poi_id": "B001535BBC"
  },
  {
    "resource_id": "res_amap_6ed98e23a0",
    "city": "上海",
    "title": "田子坊",
    "category": "街区",
    "summary": "石库门里弄改造的文艺街区。",
    "cover_url": "/static/img/res_amap_6ed98e23a0.jpg",
    "price_from": 0,
    "duration_minutes": 90,
    "rating": 4.4,
    "tags": [
      "街区",
      "文艺"
    ],
    "heat": 85,
    "booking_url": "https://www.baidu.com/s?wd=上海%20田子坊%20门票",
    "address": "泰康路210号(打浦桥地铁站1号口旁)",
    "lng": "121.468662",
    "lat": "31.208197",
    "tel": "13524529687",
    "poi_id": "B00155HO6Y"
  },
  {
    "resource_id": "res_amap_eb0da2c975",
    "city": "上海",
    "title": "武康路",
    "category": "街区",
    "summary": "梧桐掩映的历史风貌街区。",
    "cover_url": "/static/img/res_amap_eb0da2c975.jpg",
    "price_from": 0,
    "duration_minutes": 90,
    "rating": 4.6,
    "tags": [
      "街区",
      "历史"
    ],
    "heat": 83,
    "booking_url": "https://www.baidu.com/s?wd=上海%20武康路%20门票",
    "address": "徐汇区",
    "lng": "121.440627",
    "lat": "31.209252",
    "tel": [],
    "poi_id": "B0IA3PHRXP"
  },
  {
    "resource_id": "res_amap_8ff4e44275",
    "city": "广州",
    "title": "广州塔",
    "category": "景点",
    "summary": "小蛮腰地标，城市夜景核心。",
    "cover_url": "/static/img/res_amap_8ff4e44275.jpg",
    "price_from": 150,
    "duration_minutes": 120,
    "rating": 4.6,
    "tags": [
      "地标",
      "夜景"
    ],
    "heat": 91,
    "booking_url": "https://www.baidu.com/s?wd=广州%20广州塔%20门票",
    "address": "阅江西路222号",
    "lng": "113.324521",
    "lat": "23.106428",
    "tel": "020-89338222",
    "poi_id": "B00140WBI1"
  },
  {
    "resource_id": "res_amap_855e6efa43",
    "city": "广州",
    "title": "白云山",
    "category": "公园",
    "summary": "羊城第一秀，城市绿肺。",
    "cover_url": "/static/img/res_amap_855e6efa43.jpg",
    "price_from": 5,
    "duration_minutes": 180,
    "rating": 4.6,
    "tags": [
      "自然",
      "公园"
    ],
    "heat": 87,
    "booking_url": "https://www.baidu.com/s?wd=广州%20白云山%20门票",
    "address": "广园中路801号",
    "lng": "113.297041",
    "lat": "23.180245",
    "tel": "020-37222222",
    "poi_id": "B0014014AD"
  },
  {
    "resource_id": "res_amap_35c4b115fd",
    "city": "广州",
    "title": "陈家祠",
    "category": "景点",
    "summary": "岭南建筑艺术的明珠，灰塑与砖雕。",
    "cover_url": "/static/img/res_amap_35c4b115fd.jpg",
    "price_from": 10,
    "duration_minutes": 90,
    "rating": 4.7,
    "tags": [
      "建筑",
      "历史"
    ],
    "heat": 84,
    "booking_url": "https://www.baidu.com/s?wd=广州%20陈家祠%20门票",
    "address": "1号线;8号线",
    "lng": "113.246439",
    "lat": "23.125727",
    "tel": "020-66398122;020-96891",
    "poi_id": "BV10015239"
  },
  {
    "resource_id": "res_amap_c7f1d0964d",
    "city": "广州",
    "title": "沙面岛",
    "category": "街区",
    "summary": "欧陆风情历史街区。",
    "cover_url": "/static/img/res_amap_c7f1d0964d.jpg",
    "price_from": 0,
    "duration_minutes": 90,
    "rating": 4.5,
    "tags": [
      "街区",
      "历史"
    ],
    "heat": 82,
    "booking_url": "https://www.baidu.com/s?wd=广州%20沙面岛%20门票",
    "address": "荔湾区",
    "lng": "113.244450",
    "lat": "23.107810",
    "tel": [],
    "poi_id": "B00140NZ25"
  },
  {
    "resource_id": "res_amap_7c7d10fb41",
    "city": "广州",
    "title": "越秀公园",
    "category": "公园",
    "summary": "五羊雕塑所在地，老城中心公园。",
    "cover_url": "/static/img/res_amap_7c7d10fb41.jpg",
    "price_from": 0,
    "duration_minutes": 120,
    "rating": 4.5,
    "tags": [
      "公园",
      "自然"
    ],
    "heat": 80,
    "booking_url": "https://www.baidu.com/s?wd=广州%20越秀公园%20门票",
    "address": "解放北路988号",
    "lng": "113.265561",
    "lat": "23.140096",
    "tel": "020-86661950",
    "poi_id": "B00140BNNF"
  },
  {
    "resource_id": "res_amap_70b3b23d69",
    "city": "杭州",
    "title": "灵隐寺",
    "category": "景点",
    "summary": "千年古刹，飞来峰造像。",
    "cover_url": "/static/img/res_amap_70b3b23d69.jpg",
    "price_from": 45,
    "duration_minutes": 120,
    "rating": 4.7,
    "tags": [
      "宗教",
      "历史"
    ],
    "heat": 92,
    "booking_url": "https://www.baidu.com/s?wd=杭州%20灵隐寺%20门票",
    "address": "法云弄1号",
    "lng": "120.101406",
    "lat": "30.240826",
    "tel": [],
    "poi_id": "B023B02842"
  },
  {
    "resource_id": "res_amap_f49e25e051",
    "city": "杭州",
    "title": "雷峰塔",
    "category": "景点",
    "summary": "西湖十景之一，白蛇传传说地。",
    "cover_url": "/static/img/res_amap_f49e25e051.jpg",
    "price_from": 40,
    "duration_minutes": 90,
    "rating": 4.6,
    "tags": [
      "地标",
      "历史"
    ],
    "heat": 85,
    "booking_url": "https://www.baidu.com/s?wd=杭州%20雷峰塔%20门票",
    "address": "南山路15号",
    "lng": "120.148849",
    "lat": "30.230934",
    "tel": "0571-87982111",
    "poi_id": "B023B09LKR"
  },
  {
    "resource_id": "res_amap_88b8eb19a3",
    "city": "杭州",
    "title": "西溪湿地",
    "category": "公园",
    "summary": "城市湿地公园，曲水寻梅。",
    "cover_url": "/static/img/res_amap_88b8eb19a3.jpg",
    "price_from": 80,
    "duration_minutes": 180,
    "rating": 4.5,
    "tags": [
      "自然",
      "湿地"
    ],
    "heat": 84,
    "booking_url": "https://www.baidu.com/s?wd=杭州%20西溪湿地%20门票",
    "address": "天目山路518号西溪国家湿地公园(西北角)",
    "lng": "120.049486",
    "lat": "30.265452",
    "tel": [],
    "poi_id": "B0MUM5VSRP"
  },
  {
    "resource_id": "res_amap_fc3490738c",
    "city": "杭州",
    "title": "千岛湖",
    "category": "景点",
    "summary": "新安江水库形成的千岛景观。",
    "cover_url": "/static/img/res_amap_fc3490738c.jpg",
    "price_from": 130,
    "duration_minutes": 240,
    "rating": 4.6,
    "tags": [
      "自然",
      "湖泊"
    ],
    "heat": 83,
    "booking_url": "https://www.baidu.com/s?wd=杭州%20千岛湖%20门票",
    "address": "千岛湖镇",
    "lng": "119.055172",
    "lat": "29.545082",
    "tel": "0571-64816244",
    "poi_id": "B0FFFYF0GP"
  },
  {
    "resource_id": "res_amap_c1ca37888e",
    "city": "成都",
    "title": "都江堰",
    "category": "景点",
    "summary": "世界文化遗产，千年水利工程。",
    "cover_url": "/static/img/res_amap_c1ca37888e.jpg",
    "price_from": 80,
    "duration_minutes": 180,
    "rating": 4.7,
    "tags": [
      "历史",
      "水利"
    ],
    "heat": 90,
    "booking_url": "https://www.baidu.com/s?wd=成都%20都江堰%20门票",
    "address": "公园路",
    "lng": "103.610529",
    "lat": "31.003363",
    "tel": "028-96526",
    "poi_id": "B001C06PA9"
  },
  {
    "resource_id": "res_amap_4d13d37920",
    "city": "成都",
    "title": "大熊猫繁育研究基地",
    "category": "景点",
    "summary": "近距离观赏大熊猫的必去之地。",
    "cover_url": "/static/img/res_amap_4d13d37920.jpg",
    "price_from": 55,
    "duration_minutes": 180,
    "rating": 4.8,
    "tags": [
      "亲子",
      "自然"
    ],
    "heat": 96,
    "booking_url": "https://www.baidu.com/s?wd=成都%20大熊猫繁育研究基地%20门票",
    "address": "熊猫大道1375号",
    "lng": "104.138176",
    "lat": "30.740573",
    "tel": "028-83510033",
    "poi_id": "B001C7WE5S"
  },
  {
    "resource_id": "res_amap_8c4b2627eb",
    "city": "成都",
    "title": "武侯祠",
    "category": "景点",
    "summary": "三国文化圣地，君臣合祀祠庙。",
    "cover_url": "/static/img/res_amap_8c4b2627eb.jpg",
    "price_from": 50,
    "duration_minutes": 90,
    "rating": 4.6,
    "tags": [
      "历史",
      "三国"
    ],
    "heat": 86,
    "booking_url": "https://www.baidu.com/s?wd=成都%20武侯祠%20门票",
    "address": "武侯祠大街231号",
    "lng": "104.047992",
    "lat": "30.646168",
    "tel": "028-85535951",
    "poi_id": "B001C07VJ2"
  },
  {
    "resource_id": "res_amap_c954d333a0",
    "city": "成都",
    "title": "杜甫草堂",
    "category": "景点",
    "summary": "杜甫流寓成都时的故居。",
    "cover_url": "/static/img/res_amap_c954d333a0.jpg",
    "price_from": 50,
    "duration_minutes": 90,
    "rating": 4.6,
    "tags": [
      "历史",
      "文学"
    ],
    "heat": 84,
    "booking_url": "https://www.baidu.com/s?wd=成都%20杜甫草堂%20门票",
    "address": "青华路37号",
    "lng": "104.028514",
    "lat": "30.660153",
    "tel": "028-68921800;028-87345202;028-87327392",
    "poi_id": "B001C06EMZ"
  },
  {
    "resource_id": "res_amap_6b1678da99",
    "city": "成都",
    "title": "青羊宫",
    "category": "景点",
    "summary": "川西第一道观。",
    "cover_url": "/static/img/res_amap_6b1678da99.jpg",
    "price_from": 10,
    "duration_minutes": 90,
    "rating": 4.4,
    "tags": [
      "宗教"
    ],
    "heat": 76,
    "booking_url": "https://www.baidu.com/s?wd=成都%20青羊宫%20门票",
    "address": "一环路西二段9号(青羊宫地铁站C口向后步行90米)",
    "lng": "104.042609",
    "lat": "30.661542",
    "tel": "028-87766584",
    "poi_id": "B001C04CFE"
  },
  {
    "resource_id": "res_amap_9b15fc456e",
    "city": "青岛",
    "title": "八大关",
    "category": "街区",
    "summary": "万国建筑博览，海滨别墅区。",
    "cover_url": "/static/img/res_amap_9b15fc456e.jpg",
    "price_from": 0,
    "duration_minutes": 120,
    "rating": 4.7,
    "tags": [
      "街区",
      "建筑",
      "自然"
    ],
    "heat": 88,
    "booking_url": "https://www.baidu.com/s?wd=青岛%20八大关%20门票",
    "address": "武胜关支路10号",
    "lng": "120.350903",
    "lat": "36.053625",
    "tel": "0532-82870565",
    "poi_id": "B0214024B4"
  },
  {
    "resource_id": "res_amap_ac603bff8f",
    "city": "青岛",
    "title": "崂山",
    "category": "景点",
    "summary": "海上第一名山，道教名山。",
    "cover_url": "/static/img/res_amap_ac603bff8f.jpg",
    "price_from": 90,
    "duration_minutes": 240,
    "rating": 4.7,
    "tags": [
      "自然",
      "宗教"
    ],
    "heat": 89,
    "booking_url": "https://www.baidu.com/s?wd=青岛%20崂山%20门票",
    "address": "崂山景区旅游专用路",
    "lng": "120.618274",
    "lat": "36.184922",
    "tel": "0532-96616",
    "poi_id": "B021407PX0"
  },
  {
    "resource_id": "res_amap_be7761cf9d",
    "city": "青岛",
    "title": "五四广场",
    "category": "景点",
    "summary": "海滨城市广场，五月的风雕塑。",
    "cover_url": "/static/img/res_amap_be7761cf9d.jpg",
    "price_from": 0,
    "duration_minutes": 60,
    "rating": 4.5,
    "tags": [
      "地标",
      "广场"
    ],
    "heat": 84,
    "booking_url": "https://www.baidu.com/s?wd=青岛%20五四广场%20门票",
    "address": "东海西路(五四广场地铁站C口步行170米)",
    "lng": "120.384576",
    "lat": "36.062740",
    "tel": "0532-81896299",
    "poi_id": "B021402991"
  },
  {
    "resource_id": "res_amap_652ab29f62",
    "city": "青岛",
    "title": "小青岛",
    "category": "景点",
    "summary": "栈桥对面海岛公园，观海佳处。",
    "cover_url": "/static/img/res_amap_652ab29f62.jpg",
    "price_from": 10,
    "duration_minutes": 60,
    "rating": 4.4,
    "tags": [
      "自然",
      "海岛"
    ],
    "heat": 74,
    "booking_url": "https://www.baidu.com/s?wd=青岛%20小青岛%20门票",
    "address": "市南区",
    "lng": "120.323664",
    "lat": "36.053274",
    "tel": [],
    "poi_id": "B0HDXZA41V"
  },
  {
    "resource_id": "res_amap_e460003971",
    "city": "青岛",
    "title": "奥帆中心",
    "category": "景点",
    "summary": "奥运帆船比赛场地，滨海休闲。",
    "cover_url": "/static/img/res_amap_e460003971.jpg",
    "price_from": 0,
    "duration_minutes": 90,
    "rating": 4.5,
    "tags": [
      "地标",
      "海洋"
    ],
    "heat": 80,
    "booking_url": "https://www.baidu.com/s?wd=青岛%20奥帆中心%20门票",
    "address": "澳门路121号青岛奥林匹克帆船中心内",
    "lng": "120.391002",
    "lat": "36.057405",
    "tel": "0532-66562015;0532-82828998",
    "poi_id": "B02140YT1S"
  },
  {
    "resource_id": "res_amap_1144da99af",
    "city": "长沙",
    "title": "岳麓山",
    "category": "景点",
    "summary": "岳麓书院所在，赏枫胜地。",
    "cover_url": "/static/img/res_amap_1144da99af.jpg",
    "price_from": 0,
    "duration_minutes": 180,
    "rating": 4.6,
    "tags": [
      "自然",
      "历史"
    ],
    "heat": 86,
    "booking_url": "https://www.baidu.com/s?wd=长沙%20岳麓山%20门票",
    "address": "登高路58号",
    "lng": "112.936104",
    "lat": "28.183601",
    "tel": "0731-88825011",
    "poi_id": "B0FFG0BPT6"
  },
  {
    "resource_id": "res_amap_c8d72ab285",
    "city": "长沙",
    "title": "湖南省博物馆",
    "category": "博物馆",
    "summary": "马王堆汉墓出土文物。",
    "cover_url": "/static/img/res_amap_c8d72ab285.jpg",
    "price_from": 0,
    "duration_minutes": 150,
    "rating": 4.8,
    "tags": [
      "博物馆",
      "历史"
    ],
    "heat": 90,
    "booking_url": "https://www.baidu.com/s?wd=长沙%20湖南省博物馆%20门票",
    "address": "东风路50号",
    "lng": "112.993499",
    "lat": "28.211876",
    "tel": "0731-84415833;0731-84475933",
    "poi_id": "B02DB00018"
  },
  {
    "resource_id": "res_amap_7ad48740ed",
    "city": "长沙",
    "title": "太平老街",
    "category": "街区",
    "summary": "长沙老城美食与历史街区。",
    "cover_url": "/static/img/res_amap_7ad48740ed.jpg",
    "price_from": 0,
    "duration_minutes": 90,
    "rating": 4.5,
    "tags": [
      "街区",
      "美食"
    ],
    "heat": 84,
    "booking_url": "https://www.baidu.com/s?wd=长沙%20太平老街%20门票",
    "address": "解放西路449号(湘江中路地铁站2A口步行240米)",
    "lng": "112.972071",
    "lat": "28.193573",
    "tel": [],
    "poi_id": "B0FFF2FZC7"
  },
  {
    "resource_id": "res_amap_0e9c4c8a4d",
    "city": "长沙",
    "title": "天心阁",
    "category": "景点",
    "summary": "长沙古城楼，登高望远。",
    "cover_url": "/static/img/res_amap_0e9c4c8a4d.jpg",
    "price_from": 32,
    "duration_minutes": 60,
    "rating": 4.3,
    "tags": [
      "历史",
      "建筑"
    ],
    "heat": 72,
    "booking_url": "https://www.baidu.com/s?wd=长沙%20天心阁%20门票",
    "address": "天心路17号",
    "lng": "112.981861",
    "lat": "28.184754",
    "tel": "0731-85829982;0731-85155379;0731-83978268",
    "poi_id": "B02DB03ZUX"
  },
  {
    "resource_id": "res_amap_df583a8dfb",
    "city": "苏州",
    "title": "狮子林",
    "category": "景点",
    "summary": "假山王国，元代园林。",
    "cover_url": "/static/img/res_amap_df583a8dfb.jpg",
    "price_from": 30,
    "duration_minutes": 90,
    "rating": 4.7,
    "tags": [
      "园林",
      "历史"
    ],
    "heat": 87,
    "booking_url": "https://www.baidu.com/s?wd=苏州%20狮子林%20门票",
    "address": "园林路23号",
    "lng": "120.629095",
    "lat": "31.321068",
    "tel": "0512-67773263",
    "poi_id": "B020001B0C"
  },
  {
    "resource_id": "res_amap_ac5275f60f",
    "city": "苏州",
    "title": "留园",
    "category": "景点",
    "summary": "中国四大名园之一，精致典雅。",
    "cover_url": "/static/img/res_amap_ac5275f60f.jpg",
    "price_from": 45,
    "duration_minutes": 90,
    "rating": 4.7,
    "tags": [
      "园林",
      "历史"
    ],
    "heat": 88,
    "booking_url": "https://www.baidu.com/s?wd=苏州%20留园%20门票",
    "address": "阊门外留园路338号",
    "lng": "120.592260",
    "lat": "31.315369",
    "tel": "0512-962015",
    "poi_id": "B02000IFFA"
  },
  {
    "resource_id": "res_amap_662d719b01",
    "city": "苏州",
    "title": "虎丘",
    "category": "景点",
    "summary": "吴中第一名胜，虎丘塔倾斜。",
    "cover_url": "/static/img/res_amap_662d719b01.jpg",
    "price_from": 60,
    "duration_minutes": 120,
    "rating": 4.6,
    "tags": [
      "历史",
      "自然"
    ],
    "heat": 86,
    "booking_url": "https://www.baidu.com/s?wd=苏州%20虎丘%20门票",
    "address": "虎丘山门内8号",
    "lng": "120.580016",
    "lat": "31.334584",
    "tel": "0512-65323488",
    "poi_id": "B020001DMQ"
  },
  {
    "resource_id": "res_amap_25d6e540ca",
    "city": "苏州",
    "title": "平江路",
    "category": "街区",
    "summary": "依河而建的历史街区，江南水乡。",
    "cover_url": "/static/img/res_amap_25d6e540ca.jpg",
    "price_from": 0,
    "duration_minutes": 90,
    "rating": 4.6,
    "tags": [
      "街区",
      "江南"
    ],
    "heat": 84,
    "booking_url": "https://www.baidu.com/s?wd=苏州%20平江路%20门票",
    "address": "白塔东路65号",
    "lng": "120.634556",
    "lat": "31.313969",
    "tel": "0512-69163907",
    "poi_id": "B0FFG6OTD5"
  },
  {
    "resource_id": "res_amap_5f2bffebc2",
    "city": "苏州",
    "title": "周庄古镇",
    "category": "景点",
    "summary": "中国第一水乡，小桥流水人家。",
    "cover_url": "/static/img/res_amap_5f2bffebc2.jpg",
    "price_from": 100,
    "duration_minutes": 240,
    "rating": 4.6,
    "tags": [
      "古镇",
      "水乡"
    ],
    "heat": 85,
    "booking_url": "https://www.baidu.com/s?wd=苏州%20周庄古镇%20门票",
    "address": "周庄镇全福路43号",
    "lng": "120.850910",
    "lat": "31.114744",
    "tel": "4008282900",
    "poi_id": "B02000IQJS"
  },
  {
    "resource_id": "res_amap_adf730f2c1",
    "city": "重庆",
    "title": "磁器口古镇",
    "category": "街区",
    "summary": "千年古镇，巴渝风情。",
    "cover_url": "/static/img/res_amap_adf730f2c1.jpg",
    "price_from": 0,
    "duration_minutes": 120,
    "rating": 4.5,
    "tags": [
      "街区",
      "古镇"
    ],
    "heat": 88,
    "booking_url": "https://www.baidu.com/s?wd=重庆%20磁器口古镇%20门票",
    "address": "磁南街1号",
    "lng": "106.449705",
    "lat": "29.581184",
    "tel": "023-65322661",
    "poi_id": "B00170IFE4"
  },
  {
    "resource_id": "res_amap_ac8fda2b73",
    "city": "重庆",
    "title": "长江索道",
    "category": "体验",
    "summary": "跨江空中索道，山城独特体验。",
    "cover_url": "/static/img/res_amap_ac8fda2b73.jpg",
    "price_from": 20,
    "duration_minutes": 30,
    "rating": 4.5,
    "tags": [
      "体验",
      "地标"
    ],
    "heat": 85,
    "booking_url": "https://www.baidu.com/s?wd=重庆%20长江索道%20门票",
    "address": "重庆市解放碑街道新华路151号(小什字地铁站5B口旁)上新街4号重庆长江索道",
    "lng": "106.582889",
    "lat": "29.557845",
    "tel": "023-68816888",
    "poi_id": "B0FFKC768W"
  },
  {
    "resource_id": "res_amap_f6ca2c639b",
    "city": "重庆",
    "title": "解放碑",
    "category": "景点",
    "summary": "重庆地标与核心商圈。",
    "cover_url": "/static/img/res_amap_f6ca2c639b.jpg",
    "price_from": 0,
    "duration_minutes": 60,
    "rating": 4.5,
    "tags": [
      "地标",
      "商圈"
    ],
    "heat": 84,
    "booking_url": "https://www.baidu.com/s?wd=重庆%20解放碑%20门票",
    "address": "民族路177号",
    "lng": "106.575329",
    "lat": "29.557253",
    "tel": [],
    "poi_id": "B0FFG33I2E"
  },
  {
    "resource_id": "res_amap_4270dae7ea",
    "city": "重庆",
    "title": "南山一棵树",
    "category": "景点",
    "summary": "俯瞰渝中半岛夜景的最佳观景台。",
    "cover_url": "/static/img/res_amap_4270dae7ea.jpg",
    "price_from": 30,
    "duration_minutes": 60,
    "rating": 4.4,
    "tags": [
      "夜景",
      "自然"
    ],
    "heat": 78,
    "booking_url": "https://www.baidu.com/s?wd=重庆%20南山一棵树%20门票",
    "address": "南山风景区内",
    "lng": "106.602505",
    "lat": "29.545316",
    "tel": "023-62467710",
    "poi_id": "B0FFGAMI8G"
  },
  {
    "resource_id": "res_amap_b42589a5c0",
    "city": "西安",
    "title": "秦始皇兵马俑",
    "category": "景点",
    "summary": "世界第八大奇迹，秦代陶俑军阵。",
    "cover_url": "/static/img/res_amap_b42589a5c0.jpg",
    "price_from": 120,
    "duration_minutes": 180,
    "rating": 4.8,
    "tags": [
      "历史",
      "地标"
    ],
    "heat": 98,
    "booking_url": "https://www.baidu.com/s?wd=西安%20秦始皇兵马俑%20门票",
    "address": "秦陵北路",
    "lng": "109.281960",
    "lat": "34.386214",
    "tel": "029-81399001;029-81399127",
    "poi_id": "B0FFGXMLTU"
  },
  {
    "resource_id": "res_amap_143c4cdd0e",
    "city": "西安",
    "title": "大雁塔",
    "category": "景点",
    "summary": "唐代古塔，大慈恩寺。",
    "cover_url": "/static/img/res_amap_143c4cdd0e.jpg",
    "price_from": 50,
    "duration_minutes": 90,
    "rating": 4.7,
    "tags": [
      "历史",
      "地标"
    ],
    "heat": 90,
    "booking_url": "https://www.baidu.com/s?wd=西安%20大雁塔%20门票",
    "address": "慈恩路1号大慈恩寺内",
    "lng": "108.964176",
    "lat": "34.218229",
    "tel": "029-85521890",
    "poi_id": "B001D023F0"
  },
  {
    "resource_id": "res_amap_06d3e8199a",
    "city": "西安",
    "title": "西安城墙",
    "category": "景点",
    "summary": "保存最完整的古代城垣。",
    "cover_url": "/static/img/res_amap_06d3e8199a.jpg",
    "price_from": 54,
    "duration_minutes": 120,
    "rating": 4.7,
    "tags": [
      "历史",
      "建筑"
    ],
    "heat": 88,
    "booking_url": "https://www.baidu.com/s?wd=西安%20西安城墙%20门票",
    "address": "南大街2号",
    "lng": "108.948183",
    "lat": "34.275900",
    "tel": "4008313555;029-87272792",
    "poi_id": "B001D0WP6V"
  },
  {
    "resource_id": "res_amap_3227e725cd",
    "city": "西安",
    "title": "华清宫",
    "category": "景点",
    "summary": "唐华清宫遗址，骊山温泉。",
    "cover_url": "/static/img/res_amap_3227e725cd.jpg",
    "price_from": 120,
    "duration_minutes": 120,
    "rating": 4.6,
    "tags": [
      "历史",
      "园林"
    ],
    "heat": 85,
    "booking_url": "https://www.baidu.com/s?wd=西安%20华清宫%20门票",
    "address": "华清路38号",
    "lng": "109.215759",
    "lat": "34.356728",
    "tel": "029-83812003",
    "poi_id": "B001D006F1"
  },
  {
    "resource_id": "res_amap_dca7b237cd",
    "city": "西安",
    "title": "钟楼",
    "category": "景点",
    "summary": "西安城中心地标建筑。",
    "cover_url": "/static/img/res_amap_dca7b237cd.jpg",
    "price_from": 30,
    "duration_minutes": 60,
    "rating": 4.6,
    "tags": [
      "地标",
      "历史"
    ],
    "heat": 82,
    "booking_url": "https://www.baidu.com/s?wd=西安%20钟楼%20门票",
    "address": "西安地铁2号线钟楼站C出口正对面",
    "lng": "108.947030",
    "lat": "34.259430",
    "tel": [],
    "poi_id": "B001D09TAA"
  },
  {
    "resource_id": "res_amap_1ba884729f",
    "city": "南京",
    "title": "中山陵",
    "category": "景点",
    "summary": "孙中山先生陵寝，钟山风景区。",
    "cover_url": "/static/img/res_amap_1ba884729f.jpg",
    "price_from": 0,
    "duration_minutes": 120,
    "rating": 4.8,
    "tags": [
      "历史",
      "纪念"
    ],
    "heat": 92,
    "booking_url": "https://www.baidu.com/s?wd=南京%20中山陵%20门票",
    "address": "石象路7号",
    "lng": "118.854097",
    "lat": "32.054508",
    "tel": "025-85769047",
    "poi_id": "B0FFHVEECG"
  },
  {
    "resource_id": "res_amap_9743eba0d9",
    "city": "南京",
    "title": "南京博物院",
    "category": "博物馆",
    "summary": "中国三大博物馆之一。",
    "cover_url": "/static/img/res_amap_9743eba0d9.jpg",
    "price_from": 0,
    "duration_minutes": 150,
    "rating": 4.8,
    "tags": [
      "博物馆",
      "历史"
    ],
    "heat": 90,
    "booking_url": "https://www.baidu.com/s?wd=南京%20南京博物院%20门票",
    "address": "中山东路321号",
    "lng": "118.825064",
    "lat": "32.040802",
    "tel": "025-84807923",
    "poi_id": "B001907TGR"
  },
  {
    "resource_id": "res_amap_fd36fcea5a",
    "city": "南京",
    "title": "总统府",
    "category": "景点",
    "summary": "近代史重要建筑群。",
    "cover_url": "/static/img/res_amap_fd36fcea5a.jpg",
    "price_from": 35,
    "duration_minutes": 90,
    "rating": 4.6,
    "tags": [
      "历史",
      "建筑"
    ],
    "heat": 85,
    "booking_url": "https://www.baidu.com/s?wd=南京%20总统府%20门票",
    "address": "长江路292号",
    "lng": "118.797398",
    "lat": "32.044228",
    "tel": "025-84578716;025-84578888",
    "poi_id": "B00190BMRC"
  },
  {
    "resource_id": "res_amap_d65614fcd2",
    "city": "南京",
    "title": "鸡鸣寺",
    "category": "景点",
    "summary": "南朝古刹，樱花季热门。",
    "cover_url": "/static/img/res_amap_d65614fcd2.jpg",
    "price_from": 10,
    "duration_minutes": 60,
    "rating": 4.5,
    "tags": [
      "宗教",
      "历史"
    ],
    "heat": 80,
    "booking_url": "https://www.baidu.com/s?wd=南京%20鸡鸣寺%20门票",
    "address": "鸡鸣寺路1号钟山风景名胜区玄武湖景区内西南侧",
    "lng": "118.795246",
    "lat": "32.061061",
    "tel": "025-57715595",
    "poi_id": "B0FFH62KNA"
  },
  {
    "resource_id": "res_amap_beaf6e7aee",
    "city": "泉州",
    "title": "开元寺",
    "category": "景点",
    "summary": "泉州地标古刹，东西塔。",
    "cover_url": "/static/img/res_amap_beaf6e7aee.jpg",
    "price_from": 0,
    "duration_minutes": 90,
    "rating": 4.7,
    "tags": [
      "宗教",
      "历史"
    ],
    "heat": 86,
    "booking_url": "https://www.baidu.com/s?wd=泉州%20开元寺%20门票",
    "address": "西街176号",
    "lng": "118.585519",
    "lat": "24.914168",
    "tel": "0595-22382582",
    "poi_id": "B0253016EC"
  },
  {
    "resource_id": "res_amap_0fdac873d6",
    "city": "泉州",
    "title": "清源山",
    "category": "景点",
    "summary": "老君岩所在，闽南名山。",
    "cover_url": "/static/img/res_amap_0fdac873d6.jpg",
    "price_from": 70,
    "duration_minutes": 180,
    "rating": 4.6,
    "tags": [
      "自然",
      "宗教"
    ],
    "heat": 82,
    "booking_url": "https://www.baidu.com/s?wd=泉州%20清源山%20门票",
    "address": "泉山路",
    "lng": "118.610818",
    "lat": "24.942414",
    "tel": "0595-22777675",
    "poi_id": "B0253012I0"
  },
  {
    "resource_id": "res_amap_5c5cd9d970",
    "city": "泉州",
    "title": "洛阳桥",
    "category": "景点",
    "summary": "中国四大古桥之一，跨海石桥。",
    "cover_url": "/static/img/res_amap_5c5cd9d970.jpg",
    "price_from": 0,
    "duration_minutes": 60,
    "rating": 4.5,
    "tags": [
      "历史",
      "建筑"
    ],
    "heat": 78,
    "booking_url": "https://www.baidu.com/s?wd=泉州%20洛阳桥%20门票",
    "address": [],
    "lng": "118.682668",
    "lat": "24.954189",
    "tel": [],
    "poi_id": "B0253008FA"
  },
  {
    "resource_id": "res_amap_fd49880833",
    "city": "泉州",
    "title": "西街",
    "category": "街区",
    "summary": "泉州古城核心历史街区。",
    "cover_url": "/static/img/res_amap_fd49880833.jpg",
    "price_from": 0,
    "duration_minutes": 90,
    "rating": 4.5,
    "tags": [
      "街区",
      "美食"
    ],
    "heat": 80,
    "booking_url": "https://www.baidu.com/s?wd=泉州%20西街%20门票",
    "address": "丰泽区",
    "lng": "118.579473",
    "lat": "24.921578",
    "tel": [],
    "poi_id": "B0IA3AQPUL"
  }
]

def _enrich(resource):
    g = GEO.get(resource["resource_id"], {})
    out = dict(resource)
    for key in ("address", "lng", "lat", "tel", "poi_id"):
        out[key] = out.get(key) or g.get(key) or ""
    return out

def ALL_RESOURCES():
    return [_enrich(r) for r in DEFAULT_RESOURCES] + list(NEW_RESOURCES)
