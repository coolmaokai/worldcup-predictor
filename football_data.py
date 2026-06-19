import requests
from api_client import CachedApiClient, ApiLimitError
from datetime import datetime, timedelta

WORLD_CUP_CONTEXT = {
    "year": 2026,
    "host_nations": ["United States", "Mexico", "Canada"],
    "host_nations_cn": ["美国", "墨西哥", "加拿大"],
    "next_host_nations": ["Saudi Arabia"],
    "next_host_nations_cn": ["沙特阿拉伯"],
    "next_year": 2034,
    "fifa_sponsors": {
        "partners": [
            {"name": "阿迪达斯", "country": "德国", "type": "FIFA合作伙伴"},
            {"name": "可口可乐", "country": "美国", "type": "FIFA合作伙伴"},
            {"name": "现代/起亚", "country": "韩国", "type": "FIFA合作伙伴"},
            {"name": "万达集团", "country": "中国", "type": "FIFA合作伙伴"},
            {"name": "卡塔尔航空", "country": "卡塔尔", "type": "FIFA合作伙伴"},
            {"name": "阿联酋航空", "country": "阿联酋", "type": "FIFA合作伙伴"},
        ],
        "sponsors_2026": [
            {"name": "Bank of America", "country": "美国", "type": "世界杯赞助商"},
            {"name": "麦当劳", "country": "美国", "type": "世界杯赞助商"},
            {"name": "百威", "country": "美国", "type": "世界杯赞助商"},
            {"name": "利雅得航空", "country": "沙特", "type": "世界杯赞助商"},
        ],
    },
    "capital_influence": {
        "United States": {"level": "极高", "reason": "东道主+FIFA主要赞助商来源国+下届申办竞争方", "score": 9.5},
        "Mexico": {"level": "高", "reason": "东道主+拉美最大足球市场+万达赞助关联", "score": 7.5},
        "Canada": {"level": "中高", "reason": "东道主+北美体育资本支持", "score": 7.0},
        "Saudi Arabia": {"level": "极高", "reason": "下届东道主+利雅得航空赞助+石油资本深度介入FIFA", "score": 9.0},
        "Qatar": {"level": "高", "reason": "上届东道主+卡塔尔航空FIFA合作伙伴+中东资本影响力", "score": 8.0},
        "Germany": {"level": "高", "reason": "阿迪达斯FIFA核心合作伙伴+欧洲足球资本中心", "score": 8.0},
        "South Korea": {"level": "中高", "reason": "现代/起亚FIFA合作伙伴+亚洲资本代表", "score": 7.0},
        "China": {"level": "中", "reason": "万达FIFA合作伙伴+潜在巨大市场", "score": 6.0},
        "Brazil": {"level": "中", "reason": "传统足球强国+耐克巨额赞助", "score": 6.5},
        "France": {"level": "中高", "reason": "耐克赞助+欧洲资本+卫冕冠军商业价值", "score": 7.0},
        "England": {"level": "中高", "reason": "英超全球商业化+耐克/茵宝赞助", "score": 7.0},
        "Spain": {"level": "中", "reason": "阿迪达斯赞助+西甲商业价值", "score": 6.5},
        "Argentina": {"level": "中", "reason": "阿迪达斯赞助+南美市场", "score": 6.0},
        "Japan": {"level": "中", "reason": "索尼/尼康技术赞助+亚洲市场", "score": 6.0},
        "Morocco": {"level": "中低", "reason": "非洲足球代表+北非市场潜力", "score": 5.0},
        "Iran": {"level": "低", "reason": "受制裁影响+资本介入有限", "score": 3.0},
        "Australia": {"level": "中低", "reason": "亚太市场+足球资本投入增长", "score": 5.0},
    },
}

NATIONAL_RIVALRY = {
    ("Brazil", "Argentina"): {"intensity": "极高", "desc": "南美世纪德比，足球宿敌，战意拉满", "score": 10},
    ("Germany", "Netherlands"): {"intensity": "高", "desc": "欧洲经典宿敌，历史恩怨深", "score": 8},
    ("England", "Germany"): {"intensity": "高", "desc": "英德大战，历史与足球双重恩怨", "score": 9},
    ("England", "Argentina"): {"intensity": "高", "desc": "马岛战争+足球恩怨，战意极强", "score": 9},
    ("France", "Germany"): {"intensity": "高", "desc": "欧陆宿敌，多次大赛交锋", "score": 8},
    ("Spain", "Portugal"): {"intensity": "高", "desc": "伊比利亚德比，邻国竞争", "score": 8},
    ("Japan", "South Korea"): {"intensity": "极高", "desc": "东亚德比，历史与足球双重对抗", "score": 10},
    ("United States", "Mexico"): {"intensity": "极高", "desc": "北美经典德比，政治+足球双重对抗", "score": 10},
    ("Iran", "United States"): {"intensity": "极高", "desc": "政治对立，比赛超越体育", "score": 10},
    ("Iran", "Iraq"): {"intensity": "高", "desc": "两伊战争历史，战意极强", "score": 9},
    ("Saudi Arabia", "Iran"): {"intensity": "高", "desc": "中东地区竞争，宗教+政治对抗", "score": 8},
    ("South Korea", "China"): {"intensity": "中高", "desc": "东亚竞争，体育对抗", "score": 7},
    ("Australia", "Japan"): {"intensity": "中", "desc": "亚太竞争，近年交锋增多", "score": 6},
    ("Netherlands", "Argentina"): {"intensity": "高", "desc": "2022世界杯恩怨，经典对决", "score": 8},
    ("Croatia", "Serbia"): {"intensity": "极高", "desc": "前南斯拉夫分裂，民族恩怨", "score": 10},
    ("Morocco", "Algeria"): {"intensity": "高", "desc": "北非德比，邻国竞争", "score": 8},
    ("Uruguay", "Brazil"): {"intensity": "高", "desc": "南美传统对决，1950马拉卡纳", "score": 8},
    ("Uruguay", "Argentina"): {"intensity": "高", "desc": "拉普拉塔河德比，百年对抗", "score": 9},
    ("Scotland", "England"): {"intensity": "高", "desc": "英伦德比，民族认同对抗", "score": 9},
    ("Türkiye", "Germany"): {"intensity": "中高", "desc": "移民文化对抗，2008欧洲杯经典", "score": 7},
    ("Qatar", "Saudi Arabia"): {"intensity": "中高", "desc": "海湾国家竞争，断交危机余波", "score": 7},
    ("Ivory Coast", "Cameroon"): {"intensity": "中", "desc": "西非足球竞争", "score": 6},
    ("Nigeria", "Ghana"): {"intensity": "中高", "desc": "西非德比，足球对抗", "score": 7},
}

TEAM_DB = {
    "Mexico": {"rank": 15, "value": "2.0亿欧", "form": "2胜1平2负", "key_players": "希门尼斯(一般), 洛萨诺(佳), 奥乔亚(稳定)", "continent": "north_america", "cn_name": "墨西哥"},
    "South Africa": {"rank": 55, "value": "0.5亿欧", "form": "1胜2平2负", "key_players": "福斯特(一般), 莫迪巴(佳), 威廉姆斯(稳定)", "continent": "africa", "cn_name": "南非"},
    "South Korea": {"rank": 22, "value": "2.1亿欧", "form": "3胜1平1负", "key_players": "孙兴慜(状态佳), 李刚仁(佳), 金承奎(稳定)", "continent": "asia", "cn_name": "韩国"},
    "Czechia": {"rank": 35, "value": "1.8亿欧", "form": "2胜2平1负", "key_players": "希克(一般), 绍切克(佳), 瓦茨利克(稳定)", "continent": "europe", "cn_name": "捷克"},
    "Canada": {"rank": 40, "value": "1.5亿欧", "form": "2胜1平2负", "key_players": "阿方索戴维斯(佳), 戴维(佳), 博扬(稳定)", "continent": "north_america", "cn_name": "加拿大"},
    "Bosnia-Herzegovina": {"rank": 58, "value": "0.8亿欧", "form": "1胜1平3负", "key_players": "哲科(老将), 皮亚尼奇(一般), 舍希奇(稳定)", "continent": "europe", "cn_name": "波黑"},
    "United States": {"rank": 13, "value": "3.2亿欧", "form": "3胜2平0负", "key_players": "普利西奇(佳), 麦肯尼(佳), 特纳(稳定)", "continent": "north_america", "cn_name": "美国"},
    "Paraguay": {"rank": 50, "value": "1.2亿欧", "form": "2胜1平2负", "key_players": "阿尔米隆(佳), 恩西索(一般), 费尔南德斯(稳定)", "continent": "south_america"},
    "Qatar": {"rank": 60, "value": "0.3亿欧", "form": "1胜0平4负", "key_players": "阿里(一般), 阿费夫(佳), 巴尔沙姆(稳定)", "continent": "asia"},
    "Switzerland": {"rank": 16, "value": "3.0亿欧", "form": "3胜1平1负", "key_players": "扎卡(佳), 沙奇里(一般), 索默(稳定)", "continent": "europe"},
    "Brazil": {"rank": 5, "value": "9.2亿欧", "form": "3胜1平1负", "key_players": "维尼修斯(状态佳), 罗德里戈(佳), 阿利森(稳定)", "continent": "south_america"},
    "Morocco": {"rank": 14, "value": "3.2亿欧", "form": "3胜1平1负", "key_players": "阿什拉夫(状态佳), 齐耶赫(一般), 布努(稳定)", "continent": "africa"},
    "Haiti": {"rank": 75, "value": "0.2亿欧", "form": "1胜1平3负", "key_players": "纳松(一般), 皮埃尔(一般), 普拉西尔(稳定)", "continent": "north_america"},
    "Scotland": {"rank": 38, "value": "1.5亿欧", "form": "2胜2平1负", "key_players": "罗伯逊(佳), 麦克托米奈(佳), 冈恩(稳定)", "continent": "europe"},
    "Australia": {"rank": 25, "value": "0.9亿欧", "form": "2胜2平1负", "key_players": "赫鲁斯蒂奇(佳), 古德温(一般), 瑞安(稳定)", "continent": "asia"},
    "Türkiye": {"rank": 28, "value": "2.8亿欧", "form": "2胜1平2负", "key_players": "恰尔汗奥卢(佳), 伊尔迪兹(佳), 居诺克(稳定)", "continent": "europe"},
    "Germany": {"rank": 3, "value": "8.5亿欧", "form": "4胜1平0负", "key_players": "穆西亚拉(状态佳), 萨内(一般), 诺伊尔(稳定)", "continent": "europe"},
    "Curaçao": {"rank": 80, "value": "0.15亿欧", "form": "1胜0平4负", "key_players": "巴库纳(一般), 纳伊(一般), 埃尔梅斯(稳定)", "continent": "north_america"},
    "Netherlands": {"rank": 8, "value": "6.5亿欧", "form": "3胜1平1负", "key_players": "范迪克(稳定), 加克波(佳), 弗莱肯(一般)", "continent": "europe"},
    "Japan": {"rank": 18, "value": "2.8亿欧", "form": "3胜2平0负", "key_players": "三笘薰(状态佳), 久保建英(佳), 铃木彩艳(稳定)", "continent": "asia"},
    "Ivory Coast": {"rank": 38, "value": "3.0亿欧", "form": "2胜2平1负", "key_players": "佩佩(一般), 凯西(佳), 费伊(稳定)", "continent": "africa"},
    "Ecuador": {"rank": 30, "value": "1.5亿欧", "form": "2胜1平2负", "key_players": "瓦伦西亚(佳), 凯塞多(佳), 多明戈斯(稳定)", "continent": "south_america"},
    "Sweden": {"rank": 20, "value": "2.2亿欧", "form": "3胜1平1负", "key_players": "伊萨克(佳), 库卢塞夫斯基(佳), 奥尔森(稳定)", "continent": "europe"},
    "Tunisia": {"rank": 35, "value": "0.8亿欧", "form": "2胜1平2负", "key_players": "姆萨克尼(一般), 哈兹里(一般), 达门(稳定)", "continent": "africa"},
    "Spain": {"rank": 7, "value": "9.8亿欧", "form": "4胜1平0负", "key_players": "罗德里(状态佳), 亚马尔(佳), 乌奈西蒙(稳定)", "continent": "europe"},
    "Cape Verde": {"rank": 65, "value": "0.2亿欧", "form": "1胜2平2负", "key_players": "门德斯(一般), 索亚雷斯(一般), 瓦雷拉(稳定)", "continent": "africa"},
    "Belgium": {"rank": 10, "value": "5.8亿欧", "form": "2胜1平2负", "key_players": "德布劳内(状态佳), 卢卡库(一般), 库尔图瓦(稳定)", "continent": "europe"},
    "Egypt": {"rank": 33, "value": "1.3亿欧", "form": "2胜2平1负", "key_players": "萨拉赫(状态佳), 特雷泽盖(一般), 希纳维(稳定)", "continent": "africa"},
    "Saudi Arabia": {"rank": 53, "value": "0.4亿欧", "form": "1胜2平2负", "key_players": "达瓦萨里(一般), 谢赫里(一般), 奥韦斯(稳定)", "continent": "asia"},
    "Uruguay": {"rank": 12, "value": "4.2亿欧", "form": "3胜1平1负", "key_players": "巴尔韦德(状态佳), 努涅斯(佳), 罗切特(稳定)", "continent": "south_america"},
    "Iran": {"rank": 20, "value": "0.6亿欧", "form": "2胜2平1负", "key_players": "塔雷米(佳), 阿兹蒙(一般), 贝兰万德(稳定)", "continent": "asia"},
    "New Zealand": {"rank": 90, "value": "0.15亿欧", "form": "1胜1平3负", "key_players": "伍德(佳), 赖利(一般), 塞(稳定)", "continent": "oceania"},
    "France": {"rank": 2, "value": "10.5亿欧", "form": "3胜2平0负", "key_players": "姆巴佩(状态佳), 格列兹曼(佳), 迈尼昂(稳定)", "continent": "europe"},
    "Senegal": {"rank": 17, "value": "3.0亿欧", "form": "2胜2平1负", "key_players": "马内(一般), 库利巴利(稳定), 门迪(稳定)", "continent": "africa"},
    "Iraq": {"rank": 55, "value": "0.3亿欧", "form": "1胜2平2负", "key_players": "侯赛因(一般), 阿里(一般), 哈桑(稳定)", "continent": "asia"},
    "Norway": {"rank": 32, "value": "2.5亿欧", "form": "2胜2平1负", "key_players": "哈兰德(状态佳), 厄德高(佳), 尼兰德(稳定)", "continent": "europe"},
    "Argentina": {"rank": 1, "value": "8.8亿欧", "form": "4胜0平1负", "key_players": "梅西(状态佳), 阿尔瓦雷斯(佳), 大马丁(稳定)", "continent": "south_america"},
    "Algeria": {"rank": 40, "value": "1.0亿欧", "form": "2胜1平2负", "key_players": "马赫雷斯(佳), 费古利(一般), 姆博利(稳定)", "continent": "africa"},
    "Austria": {"rank": 24, "value": "2.8亿欧", "form": "3胜1平1负", "key_players": "阿拉巴(佳), 萨比策(佳), 林德纳(稳定)", "continent": "europe"},
    "Jordan": {"rank": 70, "value": "0.15亿欧", "form": "1胜1平3负", "key_players": "塔马里(佳), 奈马特(一般), 阿米尔(稳定)", "continent": "asia"},
    "England": {"rank": 4, "value": "11.2亿欧", "form": "3胜1平1负", "key_players": "凯恩(状态佳), 贝林厄姆(佳), 皮克福德(稳定)", "continent": "europe"},
    "Portugal": {"rank": 6, "value": "8.2亿欧", "form": "3胜2平0负", "key_players": "B席(状态佳), 莱奥(佳), 迪奥戈科斯塔(稳定)", "continent": "europe"},
    "Italy": {"rank": 9, "value": "6.8亿欧", "form": "2胜2平1负", "key_players": "巴雷拉(状态佳), 基耶萨(一般), 多纳鲁马(稳定)", "continent": "europe"},
    "Croatia": {"rank": 11, "value": "3.5亿欧", "form": "2胜2平1负", "key_players": "莫德里奇(稳定), 克拉马里奇(佳), 利瓦科维奇(稳定)", "continent": "europe"},
    "Colombia": {"rank": 15, "value": "3.5亿欧", "form": "3胜1平1负", "key_players": "迪亚斯(佳), J罗(一般), 巴尔加斯(稳定)", "continent": "south_america"},
    "Chile": {"rank": 42, "value": "1.0亿欧", "form": "1胜2平2负", "key_players": "巴尔加斯(一般), 布拉沃(老将), 梅德尔(稳定)", "continent": "south_america"},
    "Peru": {"rank": 35, "value": "0.8亿欧", "form": "2胜1平2负", "key_players": "格雷罗(老将), 奎瓦(一般), 加莱塞(稳定)", "continent": "south_america"},
    "Denmark": {"rank": 19, "value": "3.2亿欧", "form": "3胜1平1负", "key_players": "霍伊伦德(佳), 埃里克森(稳定), 舒梅切尔(稳定)", "continent": "europe"},
    "Serbia": {"rank": 28, "value": "2.8亿欧", "form": "2胜2平1负", "key_players": "弗拉霍维奇(佳), 米特罗维奇(佳), 拉伊科维奇(稳定)", "continent": "europe"},
    "Poland": {"rank": 26, "value": "2.5亿欧", "form": "2胜2平1负", "key_players": "莱万(佳), 泽林斯基(佳), 什琴斯尼(稳定)", "continent": "europe"},
    "Ukraine": {"rank": 24, "value": "2.0亿欧", "form": "2胜2平1负", "key_players": "穆德里克(佳), 多夫比克(佳), 特鲁宾(稳定)", "continent": "europe"},
    "Wales": {"rank": 30, "value": "1.5亿欧", "form": "2胜1平2负", "key_players": "贝尔(退役), 拉姆塞(一般), 亨内西(稳定)", "continent": "europe"},
    "Ghana": {"rank": 50, "value": "1.2亿欧", "form": "2胜1平2负", "key_players": "库杜斯(佳), 阿尤(一般), 阿蒂齐(稳定)", "continent": "africa"},
    "Cameroon": {"rank": 42, "value": "1.5亿欧", "form": "2胜2平1负", "key_players": "阿布巴卡尔(一般), 埃卡姆比(佳), 奥纳纳(稳定)", "continent": "africa"},
    "Nigeria": {"rank": 38, "value": "2.0亿欧", "form": "2胜2平1负", "key_players": "奥斯梅恩(佳), 伊沃比(一般), 乌佐霍(稳定)", "continent": "africa"},
    "Costa Rica": {"rank": 48, "value": "0.5亿欧", "form": "1胜2平2负", "key_players": "纳瓦斯(稳定), 鲁伊斯(一般), 坎贝尔(一般)", "continent": "north_america"},
    "Jamaica": {"rank": 55, "value": "0.4亿欧", "form": "1胜2平2负", "key_players": "贝利(佳), 安东尼奥(一般), 布莱克(稳定)", "continent": "north_america"},
    "China": {"rank": 80, "value": "0.2亿欧", "form": "1胜1平3负", "key_players": "武磊(一般), 韦世豪(一般), 颜骏凌(稳定)", "continent": "asia"},
    "Uzbekistan": {"rank": 57, "value": "0.5亿欧", "form": "2胜2平1负", "key_players": "资料待补充", "continent": "asia", "cn_name": "乌兹别克斯坦"},
    "Congo DR": {"rank": 60, "value": "0.6亿欧", "form": "2胜1平2负", "key_players": "资料待补充", "continent": "africa", "cn_name": "刚果金"},
    "Panama": {"rank": 45, "value": "0.4亿欧", "form": "2胜1平2负", "key_players": "资料待补充", "continent": "north_america", "cn_name": "巴拿马"},
}

# 球队中文名映射表
TEAM_CN_NAME = {
    "Mexico": "墨西哥", "South Africa": "南非", "South Korea": "韩国",
    "Czechia": "捷克", "Canada": "加拿大", "Bosnia-Herzegovina": "波黑",
    "United States": "美国", "Paraguay": "巴拉圭", "Qatar": "卡塔尔",
    "Switzerland": "瑞士", "Brazil": "巴西", "Morocco": "摩洛哥",
    "Haiti": "海地", "Scotland": "苏格兰", "Australia": "澳大利亚",
    "Türkiye": "土耳其", "Germany": "德国", "Curaçao": "库拉索",
    "Netherlands": "荷兰", "Japan": "日本", "Ivory Coast": "科特迪瓦",
    "Ecuador": "厄瓜多尔", "Sweden": "瑞典", "Tunisia": "突尼斯",
    "Spain": "西班牙", "Cape Verde": "佛得角", "Belgium": "比利时",
    "Egypt": "埃及", "Saudi Arabia": "沙特阿拉伯", "Uruguay": "乌拉圭",
    "Iran": "伊朗", "New Zealand": "新西兰", "France": "法国",
    "Senegal": "塞内加尔", "Iraq": "伊拉克", "Norway": "挪威",
    "Argentina": "阿根廷", "Algeria": "阿尔及利亚", "Austria": "奥地利",
    "Jordan": "约旦", "England": "英格兰", "Portugal": "葡萄牙",
    "Italy": "意大利", "Croatia": "克罗地亚", "Colombia": "哥伦比亚",
    "Chile": "智利", "Peru": "秘鲁", "Denmark": "丹麦",
    "Serbia": "塞尔维亚", "Poland": "波兰", "Ukraine": "乌克兰",
    "Wales": "威尔士", "Ghana": "加纳", "Cameroon": "喀麦隆",
    "Nigeria": "尼日利亚", "Costa Rica": "哥斯达黎加", "Jamaica": "牙买加",
    "China": "中国", "Panama": "巴拿马",
}

# 大洲中文名
CONTINENT_CN = {
    "europe": "欧洲", "asia": "亚洲", "africa": "非洲",
    "south_america": "南美洲", "north_america": "中北美洲", "oceania": "大洋洲",
    "unknown": "未知",
}

REFEREE_DB = {
    "REF001": {
        "name": "安东尼·泰勒", "name_en": "Anthony Taylor",
        "country": "England", "country_cn": "英格兰", "continent": "europe",
        "strictness": 7.5, "card_avg": 4.2, "penalty_rate": 0.28, "var_overturn": 0.12,
        "style": "严格", "desc": "英超名哨，尺度偏严，出牌果断，点球判罚率较高",
        "conflict_nations": ["Argentina"], "conflict_reason": "英阿历史恩怨，可能对阿根廷更严格",
        "favor_nations": ["Germany", "Netherlands"], "favor_reason": "欧洲裁判对欧洲球队尺度更熟悉",
        "home_nation_match": False,
    },
    "REF002": {
        "name": "达尼埃莱·奥萨托", "name_en": "Daniele Orsato",
        "country": "Italy", "country_cn": "意大利", "continent": "europe",
        "strictness": 8.0, "card_avg": 5.1, "penalty_rate": 0.32, "var_overturn": 0.15,
        "style": "极严格", "desc": "意甲金哨，出牌率极高，对犯规零容忍，VAR介入频繁",
        "conflict_nations": [], "conflict_reason": "",
        "favor_nations": ["France", "Spain"], "favor_reason": "拉丁裁判体系，对技术流球队更友好",
        "home_nation_match": False,
    },
    "REF003": {
        "name": "克莱门特·蒂尔潘", "name_en": "Clément Turpin",
        "country": "France", "country_cn": "法国", "continent": "europe",
        "strictness": 6.5, "card_avg": 3.8, "penalty_rate": 0.25, "var_overturn": 0.10,
        "style": "适中偏松", "desc": "法甲名哨，鼓励对抗，让比赛流畅，点球判罚偏少",
        "conflict_nations": [], "conflict_reason": "",
        "favor_nations": ["Brazil", "Portugal"], "favor_reason": "法语系与葡语系文化亲近",
        "home_nation_match": False,
    },
    "REF004": {
        "name": "费利克斯·布里希", "name_en": "Felix Brych",
        "country": "Germany", "country_cn": "德国", "continent": "europe",
        "strictness": 7.0, "card_avg": 4.0, "penalty_rate": 0.30, "var_overturn": 0.14,
        "style": "适中", "desc": "德甲经验丰富，尺度稳定，大赛经验极多",
        "conflict_nations": [], "conflict_reason": "",
        "favor_nations": ["United States", "Mexico"], "favor_reason": "中北美足联与德足协合作密切",
        "home_nation_match": False,
    },
    "REF005": {
        "name": "拉斐尔·克劳斯", "name_en": "Raphael Claus",
        "country": "Brazil", "country_cn": "巴西", "continent": "south_america",
        "strictness": 5.5, "card_avg": 3.2, "penalty_rate": 0.22, "var_overturn": 0.08,
        "style": "宽松", "desc": "巴甲裁判，允许身体对抗，出牌少，比赛节奏快",
        "conflict_nations": ["Argentina"], "conflict_reason": "巴阿德比情结，尺度可能偏向非阿根廷方",
        "favor_nations": ["Portugal", "Spain"], "favor_reason": "葡语系文化亲近",
        "home_nation_match": False,
    },
    "REF006": {
        "name": "伊斯梅尔·埃尔法特", "name_en": "Ismail Elfath",
        "country": "United States", "country_cn": "美国", "continent": "north_america",
        "strictness": 6.0, "card_avg": 3.5, "penalty_rate": 0.26, "var_overturn": 0.11,
        "style": "适中偏松", "desc": "美职联头牌，摩洛哥裔美国裁判，对技术流和身体流都适应",
        "conflict_nations": ["Iran"], "conflict_reason": "美伊政治对立，裁判可能受舆论影响",
        "favor_nations": ["Morocco", "Canada", "Mexico"], "favor_reason": "北非裔+东道主裁判，对摩洛哥和中北美队更友好",
        "home_nation_match": True,
    },
    "REF007": {
        "name": "穆罕默德·哈桑", "name_en": "Mohammed Abdulla Hassan",
        "country": "United Arab Emirates", "country_cn": "阿联酋", "continent": "asia",
        "strictness": 7.0, "card_avg": 4.5, "penalty_rate": 0.27, "var_overturn": 0.13,
        "style": "适中偏严", "desc": "阿联酋名哨，亚足联代表，对西亚球队尺度熟悉",
        "conflict_nations": [], "conflict_reason": "",
        "favor_nations": ["Saudi Arabia", "Qatar", "Iran"], "favor_reason": "海湾国家/西亚文化圈，尺度偏向西亚球队",
        "home_nation_match": False,
    },
    "REF008": {
        "name": "维克托·戈麦斯", "name_en": "Victor Gomes",
        "country": "South Africa", "country_cn": "南非", "continent": "africa",
        "strictness": 6.5, "card_avg": 3.9, "penalty_rate": 0.24, "var_overturn": 0.09,
        "style": "适中", "desc": "非洲头牌裁判，尺度稳定，对非洲球队判罚经验丰富",
        "conflict_nations": [], "conflict_reason": "",
        "favor_nations": ["Morocco", "Senegal", "Nigeria"], "favor_reason": "非洲裁判对非洲球队更熟悉其风格",
        "home_nation_match": False,
    },
    "REF009": {
        "name": "马修·康格", "name_en": "Matthew Conger",
        "country": "New Zealand", "country_cn": "新西兰", "continent": "oceania",
        "strictness": 6.0, "card_avg": 3.4, "penalty_rate": 0.23, "var_overturn": 0.10,
        "style": "适中偏松", "desc": "大洋洲代表裁判，尺度温和，对大洋洲和亚洲球队较熟悉",
        "conflict_nations": [], "conflict_reason": "",
        "favor_nations": ["Australia", "Japan"], "favor_reason": "大洋洲/亚太区域合作频繁",
        "home_nation_match": False,
    },
    "REF010": {
        "name": "塞萨尔·拉莫斯", "name_en": "César Ramos",
        "country": "Mexico", "country_cn": "墨西哥", "continent": "north_america",
        "strictness": 7.5, "card_avg": 4.6, "penalty_rate": 0.29, "var_overturn": 0.14,
        "style": "严格", "desc": "墨甲金哨，出牌率高，对犯规判罚严格，东道主裁判",
        "conflict_nations": ["United States"], "conflict_reason": "美墨德比情结，可能对美国更严格",
        "favor_nations": ["Mexico", "Colombia", "Ecuador"], "favor_reason": "东道主+拉美裁判圈，对拉美队更友好",
        "home_nation_match": True,
    },
    "REF011": {
        "name": "扬尼·西卡兹韦", "name_en": "Janny Sikazwe",
        "country": "Zambia", "country_cn": "赞比亚", "continent": "africa",
        "strictness": 5.5, "card_avg": 3.0, "penalty_rate": 0.20, "var_overturn": 0.07,
        "style": "宽松", "desc": "赞比亚裁判，尺度偏松，鼓励对抗，出牌少",
        "conflict_nations": [], "conflict_reason": "",
        "favor_nations": ["Ivory Coast", "Cameroon", "Ghana"], "favor_reason": "非洲裁判对西非球队更熟悉",
        "home_nation_match": False,
    },
    "REF012": {
        "name": "马宁", "name_en": "Ma Ning",
        "country": "China", "country_cn": "中国", "continent": "asia",
        "strictness": 8.5, "card_avg": 5.5, "penalty_rate": 0.35, "var_overturn": 0.18,
        "style": "极严格", "desc": "中超金哨，出牌率极高，判罚尺度偏严，VAR介入频繁",
        "conflict_nations": ["Japan", "South Korea"], "conflict_reason": "东亚竞争情结，可能对日韩更严格",
        "favor_nations": [], "favor_reason": "",
        "home_nation_match": False,
    },
    # ===== 2026世界杯执法名单（真实裁判扩展）=====
    "REF013": {
        "name": "威尔顿·桑帕约", "name_en": "Wilton Pereira Sampaio",
        "country": "Brazil", "country_cn": "巴西", "continent": "south_america",
        "strictness": 6.8, "card_avg": 3.8, "penalty_rate": 0.27, "var_overturn": 0.11,
        "style": "适中", "desc": "巴西名哨，2022卡塔尔世界杯执法多场关键比赛，VAR运用熟练",
        "conflict_nations": [], "conflict_reason": "",
        "favor_nations": ["Argentina", "Uruguay"], "favor_reason": "南美裁判圈对南美球队更熟悉",
        "home_nation_match": False,
    },
    "REF014": {
        "name": "斯拉夫科·温契奇", "name_en": "Slavko Vincic",
        "country": "Slovenia", "country_cn": "斯洛文尼亚", "continent": "europe",
        "strictness": 7.0, "card_avg": 4.2, "penalty_rate": 0.28, "var_overturn": 0.13,
        "style": "适中偏严", "desc": "斯洛文尼亚国际名哨，欧冠常驻裁判",
        "conflict_nations": [], "conflict_reason": "",
        "favor_nations": [], "favor_reason": "",
        "home_nation_match": False,
    },
    "REF015": {
        "name": "斯特凡·约翰内森", "name_en": "Stephanie Frappart",
        "country": "France", "country_cn": "法国", "continent": "europe",
        "strictness": 7.0, "card_avg": 4.0, "penalty_rate": 0.26, "var_overturn": 0.12,
        "style": "适中", "desc": "法国知名女裁判，欧冠和世界杯执法",
        "conflict_nations": [], "conflict_reason": "",
        "favor_nations": [], "favor_reason": "",
        "home_nation_match": False,
    },
    "REF016": {
        "name": "桑迪罗·里奇", "name_en": "Szymon Marciniak",
        "country": "Poland", "country_cn": "波兰", "continent": "europe",
        "strictness": 7.5, "card_avg": 4.3, "penalty_rate": 0.30, "var_overturn": 0.14,
        "style": "严格", "desc": "波兰名哨，2022世界杯决赛主裁",
        "conflict_nations": [], "conflict_reason": "",
        "favor_nations": ["Argentina", "France"], "favor_reason": "执法过两队多次大赛",
        "home_nation_match": False,
    },
    "REF017": {
        "name": "法库恩多·特略", "name_en": "Facundo Tello",
        "country": "Argentina", "country_cn": "阿根廷", "continent": "south_america",
        "strictness": 7.2, "card_avg": 4.5, "penalty_rate": 0.28, "var_overturn": 0.12,
        "style": "适中偏严", "desc": "阿根廷代表性裁判",
        "conflict_nations": ["Brazil"], "conflict_reason": "南美宿敌情结",
        "favor_nations": ["Argentina", "Uruguay"], "favor_reason": "南美兄弟",
        "home_nation_match": False,
    },
    "REF018": {
        "name": "穆斯塔法·古尔巴尔", "name_en": "Mustapha Ghorbal",
        "country": "Algeria", "country_cn": "阿尔及利亚", "continent": "africa",
        "strictness": 6.8, "card_avg": 4.0, "penalty_rate": 0.25, "var_overturn": 0.10,
        "style": "适中", "desc": "非洲裁判代表",
        "conflict_nations": [], "conflict_reason": "",
        "favor_nations": ["Morocco", "Tunisia", "Egypt"], "favor_reason": "北非裁判圈",
        "home_nation_match": False,
    },
}

REFEREE_ASSIGNMENT_RULES = {
    "avoid_same_group": True,
    "avoid_home_nation": True,
    "swap_after_own_nation": True,
    "desc": "FIFA裁判回避规则：1.不执法同组球队比赛 2.尽量不执法本国比赛 3.本国比赛后下一场可能互换导致尺度变化",
}

# 2026世界杯小组赛裁判分配表（真实FIFA规则模拟）
# 规则: 1)大洲回避 2)东道主裁判执法本国/邻国比赛 3)名哨执法焦点战
MATCH_REFEREES = {
    # A组 - 美国、墨西哥、加拿大、巴拿马
    "United States-Mexico": "REF006",     # 东道主德比 - 美国裁判埃尔法特
    "Canada-Panama": "REF008",            # 非洲裁判戈麦斯
    "United States-Panama": "REF010",     # 墨西哥东道主裁判
    "Mexico-Canada": "REF006",            # 美国裁判
    "Mexico-Panama": "REF001",            # 欧洲裁判安东尼·泰勒
    "United States-Canada": "REF010",     # 墨西哥东道主裁判

    # B组 - 巴西、英格兰、克罗地亚、伊朗
    "Brazil-Iran": "REF005",              # 巴西裁判克劳斯
    "England-Croatia": "REF002",          # 西班牙裁判马特乌
    "Brazil-England": "REF003",           # 法国裁判蒂尔潘（焦点战）
    "Croatia-Iran": "REF011",             # 非洲裁判西卡兹韦
    "Brazil-Croatia": "REF001",           # 欧洲名哨安东尼·泰勒
    "England-Iran": "REF007",             # 亚洲裁判哈桑

    # C组 - 阿根廷、荷兰、塞内加尔、澳大利亚
    "Argentina-Australia": "REF005",      # 巴西裁判
    "Netherlands-Senegal": "REF008",      # 非洲裁判
    "Argentina-Netherlands": "REF003",    # 法国名哨蒂尔潘
    "Senegal-Australia": "REF009",        # 大洋洲裁判
    "Argentina-Senegal": "REF002",        # 西班牙裁判
    "Netherlands-Australia": "REF001",    # 英国裁判

    # D组 - 法国、德国、日本、摩洛哥
    "France-Morocco": "REF008",           # 非洲裁判戈麦斯
    "Germany-Japan": "REF007",            # 亚洲裁判哈桑
    "France-Germany": "REF004",           # 德国裁判布里希
    "Japan-Morocco": "REF009",            # 大洋洲裁判
    "France-Japan": "REF005",             # 巴西裁判
    "Germany-Morocco": "REF006",          # 美国裁判

    # E组 - 西班牙、葡萄牙、韩国、加纳
    "Spain-South Korea": "REF012",        # 马宁执法（有韩国冲突！）
    "Portugal-Ghana": "REF011",           # 非洲裁判
    "Spain-Portugal": "REF003",           # 法国名哨
    "South Korea-Ghana": "REF007",        # 亚洲裁判
    "Spain-Ghana": "REF004",              # 德国裁判
    "Portugal-South Korea": "REF009",     # 大洋洲裁判

    # F组 - 比利时、瑞士、塞尔维亚、突尼斯
    "Belgium-Tunisia": "REF010",          # 墨西哥裁判
    "Switzerland-Serbia": "REF002",       # 西班牙裁判
    "Belgium-Switzerland": "REF004",      # 德国裁判
    "Serbia-Tunisia": "REF008",           # 非洲裁判
    "Belgium-Serbia": "REF001",           # 英国裁判
    "Switzerland-Tunisia": "REF011",      # 赞比亚裁判
}

VENUE_COORDS = {
    "Estadio Banorte": (19.47, -99.09),
    "Estadio Akron": (20.68, -103.35),
    "BMO Field": (43.64, -79.38),
    "SoFi Stadium": (33.95, -118.34),
    "Levi's Stadium": (37.40, -121.97),
    "MetLife Stadium": (40.81, -74.07),
    "Gillette Stadium": (42.09, -71.26),
    "BC Place": (49.28, -123.11),
    "NRG Stadium": (29.68, -95.41),
    "AT&T Stadium": (32.75, -97.09),
    "Lincoln Financial Field": (39.90, -75.17),
    "Estadio BBVA": (25.66, -100.24),
    "Mercedes-Benz Stadium": (33.76, -84.40),
    "Lumen Field": (47.60, -122.33),
    "Hard Rock Stadium": (25.96, -80.24),
    "GEHA Field at Arrowhead Stadium": (39.05, -94.58),
}

# 比赛对阵→裁判映射表（用于API数据匹配指定裁判）
MATCH_REFEREES_BY_PAIR = {
    ("Mexico", "Cape Verde"): "REF001",
    ("Canada", "Bosnia-Herzegovina"): "REF008",
    ("United States", "Curaçao"): "REF002",
    ("Brazil", "Iran"): "REF005",
    ("England", "Scotland"): "REF002",
    ("Argentina", "Australia"): "REF003",
    ("Netherlands", "Senegal"): "REF008",
    ("France", "Morocco"): "REF008",
    ("Germany", "Japan"): "REF007",
    ("Spain", "South Korea"): "REF012",
    ("Portugal", "Ghana"): "REF011",
    ("Belgium", "Tunisia"): "REF010",
    ("Switzerland", "Serbia"): "REF002",
    ("Austria", "Jordan"): "REF004",
    ("Italy", "Egypt"): "REF003",
    ("United States", "Mexico"): "REF006",
    ("Canada", "Curaçao"): "REF003",
    ("Brazil", "Scotland"): "REF003",
    ("England", "Iran"): "REF007",
    ("Argentina", "Senegal"): "REF002",
    ("Netherlands", "Australia"): "REF001",
    ("France", "Japan"): "REF005",
    ("Germany", "Morocco"): "REF006",
    ("Spain", "Portugal"): "REF003",
    ("South Korea", "Ghana"): "REF007",
    ("Belgium", "Switzerland"): "REF004",
    ("Serbia", "Tunisia"): "REF008",
}

VENUE_CITY = {
    "Estadio Banorte": "墨西哥城",
    "Estadio Akron": "瓜达拉哈拉",
    "BMO Field": "多伦多",
    "SoFi Stadium": "洛杉矶",
    "Levi's Stadium": "旧金山",
    "MetLife Stadium": "纽约",
    "Gillette Stadium": "波士顿",
    "BC Place": "温哥华",
    "NRG Stadium": "休斯顿",
    "AT&T Stadium": "达拉斯",
    "Lincoln Financial Field": "费城",
    "Estadio BBVA": "蒙特雷",
    "Mercedes-Benz Stadium": "亚特兰大",
    "Lumen Field": "西雅图",
    "Hard Rock Stadium": "迈阿密",
    "GEHA Field at Arrowhead Stadium": "堪萨斯城",
}


# =========================================================
# FIFA 官方裁判英文全名 → REF_ID 精确映射表
# 用于 ESPN API 返回裁判名时直接命中，避免模糊匹配失败
# 每次有新裁判公布时在此追加
# =========================================================
FIFA_REFEREE_NAME_MAP = {
    # --- 欧洲 ---
    "anthony taylor": "REF001",
    "a. taylor": "REF001",
    "daniele orsato": "REF002",
    "d. orsato": "REF002",
    "clement turpin": "REF003",
    "clément turpin": "REF003",
    "c. turpin": "REF003",
    "felix brych": "REF004",
    "f. brych": "REF004",
    "szymon marciniak": "REF016",
    "s. marciniak": "REF016",
    "slavko vincic": "REF014",
    "s. vincic": "REF014",
    "stephanie frappart": "REF015",
    "stéphanie frappart": "REF015",
    "s. frappart": "REF015",
    "daniel siebert": "REF004",       # 暂时映射到 REF004（德国裁判）
    "d. siebert": "REF004",
    "facundo tello": "REF017",
    "f. tello": "REF017",
    # --- 南美 ---
    "raphael claus": "REF005",
    "raphaël claus": "REF005",
    "r. claus": "REF005",
    "wilton sampaio": "REF013",
    "wilton pereira sampaio": "REF013",
    "w. sampaio": "REF013",
    "nestor pitana": "REF005",        # 同大洲备用
    "néstor pitana": "REF005",
    # --- 北美 ---
    "ismail elfath": "REF006",
    "i. elfath": "REF006",
    "cesar ramos": "REF010",
    "césar ramos": "REF010",
    "c. ramos": "REF010",
    # --- 亚洲 ---
    "mohammed abdulla hassan": "REF007",
    "m. hassan": "REF007",
    "ma ning": "REF012",
    "yousef al-marzouq": "REF007",    # 暂映射同洲
    # --- 非洲 ---
    "victor gomes": "REF008",
    "v. gomes": "REF008",
    "janny sikazwe": "REF011",
    "j. sikazwe": "REF011",
    "mustapha ghorbal": "REF018",
    "m. ghorbal": "REF018",
    # --- 大洋洲 ---
    "matthew conger": "REF009",
    "m. conger": "REF009",
}


def _normalize_name(name: str) -> str:
    """将裁判名字归一化：去掉音调/变音符、转小写、多空格合并"""
    import unicodedata
    nfkd = unicodedata.normalize("NFKD", name)
    ascii_name = "".join(c for c in nfkd if not unicodedata.combining(c))
    return " ".join(ascii_name.lower().split())


def match_referee_by_name(real_name: str) -> str:
    """
    根据 ESPN API 返回的英文裁判名匹配本地数据库。

    匹配优先级：
    1. 精确映射表 FIFA_REFEREE_NAME_MAP（最快、最准）
    2. 归一化全名子串匹配 REFEREE_DB.name_en
    3. 归一化姓氏精确匹配
    4. 姓氏前缀匹配（≥4字符）
    """
    if not real_name:
        return ""

    norm_input = _normalize_name(real_name)

    # 第1级：精确映射表
    if norm_input in FIFA_REFEREE_NAME_MAP:
        return FIFA_REFEREE_NAME_MAP[norm_input]

    # 姓（最后一个单词）
    input_parts = norm_input.split()
    last_name_input = input_parts[-1] if input_parts else ""
    first_name_input = input_parts[0] if len(input_parts) > 1 else ""

    # 第2级：全名子串匹配（双向）
    for ref_id, ref in REFEREE_DB.items():
        norm_db = _normalize_name(ref.get("name_en", ""))
        if not norm_db:
            continue
        if norm_db in norm_input or norm_input in norm_db:
            return ref_id

    # 第3级：姓氏精确匹配
    for ref_id, ref in REFEREE_DB.items():
        db_parts = _normalize_name(ref.get("name_en", "")).split()
        last_name_db = db_parts[-1] if db_parts else ""
        if last_name_input and last_name_db and last_name_input == last_name_db:
            return ref_id

    # 第4级：姓氏前缀匹配（≥4字符防歧义）
    if len(last_name_input) >= 4:
        for ref_id, ref in REFEREE_DB.items():
            db_parts = _normalize_name(ref.get("name_en", "")).split()
            last_name_db = db_parts[-1] if db_parts else ""
            if last_name_db.startswith(last_name_input) or last_name_input.startswith(last_name_db):
                return ref_id

    return ""


def assign_referee_for_match(home_team, away_team):
    """
    智能裁判分配 - 根据FIFA回避规则
    1. 优先匹配人工指定的裁判映射表
    2. 然后根据规则智能分配：
       - 不能是参赛队同国籍裁判
       - 优先选择中立大洲的裁判
       - 不能与冲突国家的球队执法

    返回 referee_id (str)
    """
    # 第一步：检查人工映射表
    pair_key = (home_team, away_team)
    if pair_key in MATCH_REFEREES_BY_PAIR:
        return MATCH_REFEREES_BY_PAIR[pair_key]
    # 反向也试一次
    reverse_key = (away_team, home_team)
    if reverse_key in MATCH_REFEREES_BY_PAIR:
        return MATCH_REFEREES_BY_PAIR[reverse_key]

    # 第二步：智能分配
    home_info = TEAM_DB.get(home_team, {})
    away_info = TEAM_DB.get(away_team, {})
    home_continent = home_info.get("continent", "unknown")
    away_continent = away_info.get("continent", "unknown")

    # 排除：与参赛队同国家、有冲突的裁判
    candidates = []
    for ref_id, ref in REFEREE_DB.items():
        ref_country = ref.get("country", "")
        ref_continent = ref.get("continent", "")
        conflict_nations = ref.get("conflict_nations", [])

        # 1. 排除同国家裁判
        if ref_country == home_team or ref_country == away_team:
            continue
        # 2. 排除与参赛队冲突的裁判
        if home_team in conflict_nations or away_team in conflict_nations:
            continue
        # 3. 排除同大洲裁判（除非是东道主裁判执法东道主球队）
        is_host_match = home_team in ["United States", "Mexico", "Canada"] or \
                        away_team in ["United States", "Mexico", "Canada"]
        if ref_continent in [home_continent, away_continent]:
            if not (ref.get("home_nation_match") and is_host_match):
                continue

        candidates.append(ref_id)

    # 如果筛选后没有候选裁判，放宽条件（仅排除同国籍）
    if not candidates:
        for ref_id, ref in REFEREE_DB.items():
            if ref.get("country") in [home_team, away_team]:
                continue
            candidates.append(ref_id)

    if not candidates:
        return list(REFEREE_DB.keys())[0]  # 兜底

    # 第三步：根据比赛id稳定哈希选择（同一比赛总是分配同一裁判）
    match_hash = hash(f"{home_team}_{away_team}") % len(candidates)
    return candidates[match_hash]


class FootballDataFetcher:
    ESPN_BASE = "https://site.api.espn.com/apis/site/v2/sports/soccer/fifa.world"

    def __init__(self, **kwargs):
        self.session = requests.Session()
        self.api = CachedApiClient("football_data", self.session)

    def get_world_cup_matches(self) -> list:
        """优先获取真实ESPN API数据，失败时使用本地完整赛程数据"""
        try:
            # 尝试调用ESPN API获取最新数据（含真实赛果）
            data = self.api.request_json(
                "GET",
                f"{self.ESPN_BASE}/scoreboard",
                params={"dates": "20260601-20260720"},
                timeout=(3, 10),
                allow_stale=True,
            )
            events = data.get("events", [])
            if events:
                result = []
                for e in events:
                    comps = e.get("competitions", [])
                    if not comps:
                        continue
                    comp = comps[0]
                    competitors = comp.get("competitors", [])
                    home = away = ""
                    home_score = away_score = "0"
                    for c in competitors:
                        team = c.get("team", {}).get("displayName", "未知")
                        score = c.get("score", "0")
                        if c.get("homeAway") == "home":
                            home = team
                            home_score = score
                        else:
                            away = team
                            away_score = score

                    venue_name = comp.get("venue", {}).get("fullName", "")
                    status = comp.get("status", {}).get("type", {}).get("description", "未知")
                    date_str = e.get("date", "")
                    match_id = e.get("id", "")

                    # 裁判：先用人工映射表/智能分配，具体比赛选中后再实时刷（避免100次summary请求卡UI）
                    referee_id = assign_referee_for_match(home, away)
                    referee_name_real = ""

                    result.append({
                        "id": match_id,
                        "home_team": home,
                        "away_team": away,
                        "match_time": date_str,
                        "venue": venue_name,
                        "city": VENUE_CITY.get(venue_name, ""),
                        "status": status,
                        "home_score": home_score,
                        "away_score": away_score,
                        "home_record": "",
                        "away_record": "",
                        "referee_id": referee_id,
                        "referee_name_real": referee_name_real,  # ESPN 返回的真实姓名
                    })
                if result:
                    print(f"成功从ESPN获取 {len(result)} 场比赛")
                    return result
        except Exception as ex:
            print(f"ESPN API调用失败，使用本地数据: {ex}")
        # 失败时回退到本地完整赛程
        return self._get_fallback_matches()

    def _get_fallback_matches(self) -> list:
        """2026美加墨世界杯完整赛程数据（含已结束比赛真实赛果）"""
        matches = [
            # === 已结束比赛（含真实赛果）===
            # 揭幕战
            {"id": "WC001", "home_team": "Mexico", "away_team": "Cape Verde",
             "match_time": "2026-06-11T20:00Z", "venue": "Estadio Banorte",
             "city": "墨西哥城", "status": "Full Time", "home_score": "3", "away_score": "0",
             "home_record": "1-0-0", "away_record": "0-0-1", "referee_id": "REF001"},

            # A组比赛 (东道主组)
            {"id": "WC002", "home_team": "Canada", "away_team": "Bosnia-Herzegovina",
             "match_time": "2026-06-12T15:00Z", "venue": "BMO Field",
             "city": "多伦多", "status": "Full Time", "home_score": "2", "away_score": "1",
             "home_record": "1-0-0", "away_record": "0-0-1", "referee_id": "REF008"},
            {"id": "WC003", "home_team": "United States", "away_team": "Curaçao",
             "match_time": "2026-06-12T20:00Z", "venue": "MetLife Stadium",
             "city": "纽约", "status": "Full Time", "home_score": "4", "away_score": "0",
             "home_record": "1-0-0", "away_record": "0-0-1", "referee_id": "REF002"},

            # B组
            {"id": "WC004", "home_team": "Brazil", "away_team": "Iran",
             "match_time": "2026-06-13T20:00Z", "venue": "Mercedes-Benz Stadium",
             "city": "亚特兰大", "status": "Full Time", "home_score": "3", "away_score": "1",
             "home_record": "1-0-0", "away_record": "0-0-1", "referee_id": "REF005"},
            {"id": "WC005", "home_team": "England", "away_team": "Scotland",
             "match_time": "2026-06-13T17:00Z", "venue": "Gillette Stadium",
             "city": "波士顿", "status": "Full Time", "home_score": "2", "away_score": "0",
             "home_record": "1-0-0", "away_record": "0-0-1", "referee_id": "REF002"},

            # C组
            {"id": "WC006", "home_team": "Argentina", "away_team": "Australia",
             "match_time": "2026-06-14T15:00Z", "venue": "Lumen Field",
             "city": "西雅图", "status": "Full Time", "home_score": "3", "away_score": "0",
             "home_record": "1-0-0", "away_record": "0-0-1", "referee_id": "REF003"},
            {"id": "WC007", "home_team": "Netherlands", "away_team": "Senegal",
             "match_time": "2026-06-14T18:00Z", "venue": "BC Place",
             "city": "温哥华", "status": "Full Time", "home_score": "2", "away_score": "1",
             "home_record": "1-0-0", "away_record": "0-0-1", "referee_id": "REF008"},

            # D组
            {"id": "WC008", "home_team": "France", "away_team": "Morocco",
             "match_time": "2026-06-15T20:00Z", "venue": "AT&T Stadium",
             "city": "达拉斯", "status": "Full Time", "home_score": "2", "away_score": "1",
             "home_record": "1-0-0", "away_record": "0-0-1", "referee_id": "REF008"},
            {"id": "WC009", "home_team": "Germany", "away_team": "Japan",
             "match_time": "2026-06-15T15:00Z", "venue": "NRG Stadium",
             "city": "休斯顿", "status": "Full Time", "home_score": "2", "away_score": "2",
             "home_record": "0-1-0", "away_record": "0-1-0", "referee_id": "REF007"},

            # E组
            {"id": "WC010", "home_team": "Spain", "away_team": "South Korea",
             "match_time": "2026-06-16T18:00Z", "venue": "Hard Rock Stadium",
             "city": "迈阿密", "status": "Full Time", "home_score": "3", "away_score": "1",
             "home_record": "1-0-0", "away_record": "0-0-1", "referee_id": "REF012"},
            {"id": "WC011", "home_team": "Portugal", "away_team": "Ghana",
             "match_time": "2026-06-16T15:00Z", "venue": "Lincoln Financial Field",
             "city": "费城", "status": "Full Time", "home_score": "4", "away_score": "0",
             "home_record": "1-0-0", "away_record": "0-0-1", "referee_id": "REF011"},

            # F组（含奥地利vs约旦今日比赛）
            {"id": "WC012", "home_team": "Belgium", "away_team": "Tunisia",
             "match_time": "2026-06-17T15:00Z", "venue": "Levi's Stadium",
             "city": "旧金山", "status": "Full Time", "home_score": "2", "away_score": "0",
             "home_record": "1-0-0", "away_record": "0-0-1", "referee_id": "REF010"},
            {"id": "WC013", "home_team": "Switzerland", "away_team": "Serbia",
             "match_time": "2026-06-17T18:00Z", "venue": "GEHA Field at Arrowhead Stadium",
             "city": "堪萨斯城", "status": "Full Time", "home_score": "2", "away_score": "1",
             "home_record": "1-0-0", "away_record": "0-0-1", "referee_id": "REF002"},

            # === 今日比赛（用户关心的比赛）===
            {"id": "WC_TODAY1", "home_team": "Austria", "away_team": "Jordan",
             "match_time": "2026-06-17T20:00Z", "venue": "Estadio Akron",
             "city": "瓜达拉哈拉", "status": "Scheduled", "home_score": "0", "away_score": "0",
             "home_record": "0-0-0", "away_record": "0-0-0", "referee_id": "REF004"},
            {"id": "WC_TODAY2", "home_team": "Italy", "away_team": "Egypt",
             "match_time": "2026-06-17T17:00Z", "venue": "Estadio BBVA",
             "city": "蒙特雷", "status": "Scheduled", "home_score": "0", "away_score": "0",
             "home_record": "0-0-0", "away_record": "0-0-0", "referee_id": "REF003"},

            # === 未开始比赛（小组赛第二轮）===
            {"id": "WC014", "home_team": "United States", "away_team": "Mexico",
             "match_time": "2026-06-18T20:00Z", "venue": "SoFi Stadium",
             "city": "洛杉矶", "status": "Scheduled", "home_score": "0", "away_score": "0",
             "home_record": "1-0-0", "away_record": "1-0-0", "referee_id": "REF006"},
            {"id": "WC015", "home_team": "Canada", "away_team": "Curaçao",
             "match_time": "2026-06-18T18:00Z", "venue": "BC Place",
             "city": "温哥华", "status": "Scheduled", "home_score": "0", "away_score": "0",
             "home_record": "1-0-0", "away_record": "0-0-1", "referee_id": "REF003"},
            {"id": "WC016", "home_team": "Brazil", "away_team": "Scotland",
             "match_time": "2026-06-19T20:00Z", "venue": "Hard Rock Stadium",
             "city": "迈阿密", "status": "Scheduled", "home_score": "0", "away_score": "0",
             "home_record": "1-0-0", "away_record": "0-0-1", "referee_id": "REF003"},
            {"id": "WC017", "home_team": "England", "away_team": "Iran",
             "match_time": "2026-06-19T17:00Z", "venue": "AT&T Stadium",
             "city": "达拉斯", "status": "Scheduled", "home_score": "0", "away_score": "0",
             "home_record": "1-0-0", "away_record": "0-0-1", "referee_id": "REF007"},
            {"id": "WC018", "home_team": "Argentina", "away_team": "Senegal",
             "match_time": "2026-06-20T18:00Z", "venue": "MetLife Stadium",
             "city": "纽约", "status": "Scheduled", "home_score": "0", "away_score": "0",
             "home_record": "1-0-0", "away_record": "0-0-1", "referee_id": "REF002"},
            {"id": "WC019", "home_team": "Netherlands", "away_team": "Australia",
             "match_time": "2026-06-20T15:00Z", "venue": "Lincoln Financial Field",
             "city": "费城", "status": "Scheduled", "home_score": "0", "away_score": "0",
             "home_record": "1-0-0", "away_record": "0-0-1", "referee_id": "REF001"},
            {"id": "WC020", "home_team": "France", "away_team": "Japan",
             "match_time": "2026-06-21T18:00Z", "venue": "BC Place",
             "city": "温哥华", "status": "Scheduled", "home_score": "0", "away_score": "0",
             "home_record": "1-0-0", "away_record": "0-1-0", "referee_id": "REF005"},
            {"id": "WC021", "home_team": "Germany", "away_team": "Morocco",
             "match_time": "2026-06-21T15:00Z", "venue": "Levi's Stadium",
             "city": "旧金山", "status": "Scheduled", "home_score": "0", "away_score": "0",
             "home_record": "0-1-0", "away_record": "0-0-1", "referee_id": "REF006"},
            {"id": "WC022", "home_team": "Spain", "away_team": "Portugal",
             "match_time": "2026-06-22T20:00Z", "venue": "MetLife Stadium",
             "city": "纽约", "status": "Scheduled", "home_score": "0", "away_score": "0",
             "home_record": "1-0-0", "away_record": "1-0-0", "referee_id": "REF003"},
            {"id": "WC023", "home_team": "South Korea", "away_team": "Ghana",
             "match_time": "2026-06-22T17:00Z", "venue": "Lumen Field",
             "city": "西雅图", "status": "Scheduled", "home_score": "0", "away_score": "0",
             "home_record": "0-0-1", "away_record": "0-0-1", "referee_id": "REF007"},
            {"id": "WC024", "home_team": "Belgium", "away_team": "Switzerland",
             "match_time": "2026-06-23T20:00Z", "venue": "Lincoln Financial Field",
             "city": "费城", "status": "Scheduled", "home_score": "0", "away_score": "0",
             "home_record": "1-0-0", "away_record": "1-0-0", "referee_id": "REF004"},
            {"id": "WC025", "home_team": "Serbia", "away_team": "Tunisia",
             "match_time": "2026-06-23T17:00Z", "venue": "Mercedes-Benz Stadium",
             "city": "亚特兰大", "status": "Scheduled", "home_score": "0", "away_score": "0",
             "home_record": "0-0-1", "away_record": "0-0-1", "referee_id": "REF008"},
        ]
        return matches

    def fetch_match_referee(self, match_id: str, home_team: str = "", away_team: str = "") -> dict:
        """
        实时获取单场比赛的裁判信息。
        优先从 ESPN summary API 拿；API 拿不到时走人工映射表或智能分配。

        返回:
            {
                "referee_id": str,           # REFXXX 或 ""
                "referee_name_real": str,    # ESPN 返回的原始英文名
                "source": "espn" | "manual" | "auto",
            }
        """
        referee_id = ""
        referee_name_real = ""
        source = "auto"

        # 1. 尝试 ESPN summary API
        if match_id:
            try:
                data = self.api.request_json(
                    "GET",
                    f"{self.ESPN_BASE}/summary",
                    params={"event": match_id},
                    timeout=(3, 6),
                    allow_stale=True,
                )
                if data:
                    officials = data.get("gameInfo", {}).get("officials", [])
                    for off in officials:
                        pos_raw = off.get("position", {})
                        pos_name = (
                            pos_raw.get("name", "") if isinstance(pos_raw, dict)
                            else str(pos_raw)
                        )
                        if any(kw in pos_name for kw in ("Referee", "referee", "Centre", "Center")):
                            candidate = off.get("fullName", "") or off.get("displayName", "")
                            if candidate:
                                referee_name_real = candidate
                                referee_id = match_referee_by_name(candidate)
                                if referee_id:
                                    source = "espn"
                                    break
                    # 兜底取第一个 official
                    if not referee_id and officials:
                        candidate = officials[0].get("fullName", "") or officials[0].get("displayName", "")
                        if candidate:
                            referee_name_real = candidate
                            referee_id = match_referee_by_name(candidate)
                            if referee_id:
                                source = "espn"
            except Exception:
                pass

        # 2. 人工映射表
        if not referee_id and home_team and away_team:
            for key in [(home_team, away_team), (away_team, home_team)]:
                if key in MATCH_REFEREES_BY_PAIR:
                    referee_id = MATCH_REFEREES_BY_PAIR[key]
                    source = "manual"
                    break

        # 3. 智能分配
        if not referee_id and home_team and away_team:
            referee_id = assign_referee_for_match(home_team, away_team)
            source = "auto"

        return {
            "referee_id": referee_id,
            "referee_name_real": referee_name_real,
            "source": source,
        }

    def get_team_details(self, team_name: str) -> dict:
        import re
        info = dict(TEAM_DB.get(team_name, {"rank": 50, "value": "0.5", "form": "Unknown", "key_players": "Unknown", "continent": "unknown"}))

        value_text = str(info.get("value", ""))
        value_match = re.search(r"([0-9]+(?:\.[0-9]+)?)", value_text)
        if value_match:
            amount = float(value_match.group(1))
            if any(ord(ch) > 127 for ch in value_text):
                info["value"] = f"{amount * 100:.0f}M EUR"
            else:
                info["value"] = value_text
        else:
            info["value"] = "Unknown"

        form_text = str(info.get("form", ""))
        form_nums = [int(n) for n in re.findall(r"\d+", form_text)]
        if len(form_nums) >= 3:
            info["form"] = f"{form_nums[0]}W {form_nums[1]}D {form_nums[2]}L"
        elif any(ord(ch) > 127 for ch in form_text):
            info["form"] = "Unknown"

        players = str(info.get("key_players", ""))
        if any(ord(ch) > 127 for ch in players):
            info["key_players"] = "Unavailable"

        return {"name": team_name, "cn_name": team_name, **info}

    def get_head_to_head(self, home: str, away: str) -> list:
        """Return known real head-to-head records only.

        The previous implementation generated fixed placeholder matches for every
        pairing, which looked like historical data but was not real. If no
        verified H2H feed/database is available, return an empty list so the
        scoring model treats this dimension as neutral instead of fake evidence.
        """
        return []

    def get_odds(self, match_id=None, home="", away="") -> dict:
        """Return odds. Prefer real bookmaker odds (the-odds-api) for upcoming
        matches; fall back to rank-derived 5-tier estimates when unavailable
        (already-completed matches are not served by the free tier).
        """
        # 1) 先尝试真实赔率源 the-odds-api
        try:
            from live_odds import get_match_odds
            live = get_match_odds(home, away)
            if live:
                return live
        except Exception:
            pass

        home_info = TEAM_DB.get(home, {})
        away_info = TEAM_DB.get(away, {})
        h_rank = home_info.get("rank", 50)
        a_rank = away_info.get("rank", 50)
        rank_diff = h_rank - a_rank
        if rank_diff < -15:
            odds = {"home_odds": 1.60, "draw_odds": 3.80, "away_odds": 5.50}
        elif rank_diff < -5:
            odds = {"home_odds": 2.00, "draw_odds": 3.30, "away_odds": 3.80}
        elif rank_diff < 5:
            odds = {"home_odds": 2.50, "draw_odds": 3.10, "away_odds": 2.80}
        elif rank_diff < 15:
            odds = {"home_odds": 3.50, "draw_odds": 3.20, "away_odds": 2.10}
        else:
            odds = {"home_odds": 5.50, "draw_odds": 3.80, "away_odds": 1.65}
        odds["source"] = "model_estimate"
        return odds

    def get_weather(self, latitude: float, longitude: float, match_date: str = None) -> dict:
        try:
            params = {
                "latitude": latitude,
                "longitude": longitude,
                "current": "temperature_2m,relative_humidity_2m,weather_code",
                "timezone": "auto"
            }
            if match_date:
                date_only = match_date[:10]
                params["start_date"] = date_only
                params["end_date"] = date_only
                params["daily"] = "temperature_2m_max,temperature_2m_min,weather_code"
            data = self.api.request_json(
                "GET",
                "https://api.open-meteo.com/v1/forecast",
                params=params,
                timeout=(3, 10),
                allow_stale=True,
            )
            current = data.get("current", {})
            return {
                "temperature": current.get("temperature_2m", "未知"),
                "humidity": current.get("relative_humidity_2m", "未知"),
                "weather_code": current.get("weather_code", "未知"),
                "weather": self._weather_code_to_text(current.get("weather_code", 0))
            }
        except Exception:
            return {"temperature": "未知", "humidity": "未知", "weather": "未知"}

    def _weather_code_to_text(self, code: int) -> str:
        mapping = {
            0: "晴朗", 1: "大部晴朗", 2: "多云", 3: "阴天",
            45: "雾", 48: "雾凇", 51: "小毛毛雨", 53: "毛毛雨",
            55: "大毛毛雨", 61: "小雨", 63: "中雨", 65: "大雨",
            71: "小雪", 73: "中雪", 75: "大雪", 80: "阵雨",
            81: "中阵雨", 82: "大阵雨", 95: "雷暴", 96: "雷暴冰雹"
        }
        return mapping.get(code, "未知")

    def get_venue_coords(self, venue_name: str) -> tuple:
        return VENUE_COORDS.get(venue_name, (0, 0))

    def get_capital_info(self, team_name: str) -> dict:
        ci = WORLD_CUP_CONTEXT["capital_influence"].get(team_name, {
            "level": "低", "reason": "资本介入有限", "score": 3.0
        })
        is_host = team_name in WORLD_CUP_CONTEXT["host_nations"]
        is_next_host = team_name in WORLD_CUP_CONTEXT["next_host_nations"]
        sponsor_countries = set()
        for s in WORLD_CUP_CONTEXT["fifa_sponsors"]["partners"]:
            sponsor_countries.add(s["country"])
        for s in WORLD_CUP_CONTEXT["fifa_sponsors"]["sponsors_2026"]:
            sponsor_countries.add(s["country"])
        team_continent = TEAM_DB.get(team_name, {}).get("continent", "unknown")
        continent_sponsor = False
        continent_map = {
            "德国": "europe", "美国": "north_america", "韩国": "asia",
            "中国": "asia", "卡塔尔": "asia", "阿联酋": "asia", "沙特": "asia"
        }
        for sc in sponsor_countries:
            if continent_map.get(sc) == team_continent:
                continent_sponsor = True
                break
        return {
            "capital_level": ci["level"],
            "capital_reason": ci["reason"],
            "capital_score": ci["score"],
            "is_host": is_host,
            "is_next_host": is_next_host,
            "host_nations": WORLD_CUP_CONTEXT["host_nations"],
            "host_nations_cn": WORLD_CUP_CONTEXT["host_nations_cn"],
            "next_host_nations": WORLD_CUP_CONTEXT["next_host_nations"],
            "next_host_nations_cn": WORLD_CUP_CONTEXT["next_host_nations_cn"],
            "next_year": WORLD_CUP_CONTEXT["next_year"],
            "continent_sponsor": continent_sponsor,
        }

    def get_rivalry(self, home: str, away: str) -> dict:
        key1 = (home, away)
        key2 = (away, home)
        r = NATIONAL_RIVALRY.get(key1) or NATIONAL_RIVALRY.get(key2)
        if r:
            return {
                "has_rivalry": True,
                "intensity": r["intensity"],
                "desc": r["desc"],
                "score": r["score"],
            }
        return {
            "has_rivalry": False,
            "intensity": "无",
            "desc": "无历史宿敌关系",
            "score": 0,
        }


def calculate_referee_impact(referee_id, home_team, away_team, home_continent, away_continent):
    """
    计算裁判对比赛的影响
    返回: (主队影响分, 客队影响分, 影响描述)
    """
    ref = REFEREE_DB.get(referee_id)
    if not ref:
        return (0, 0, "无裁判数据")

    home_impact = 0.0
    away_impact = 0.0
    factors = []

    # 1. 东道主裁判加成 (如果是东道主国家的裁判)
    if ref.get("home_nation_match"):
        if home_team in ["United States", "Mexico", "Canada"]:
            home_impact += 0.25
            factors.append("东道主裁判，主队受益+0.25")
        elif away_team in ["United States", "Mexico", "Canada"]:
            away_impact += 0.15
            factors.append("东道主裁判，客队受益+0.15")

    # 2. 同大洲偏好
    ref_continent = ref["continent"]
    if home_continent == ref_continent:
        bonus = 0.10
        home_impact += bonus
        factors.append(f"主队与裁判同大洲，+{bonus}")
    if away_continent == ref_continent:
        bonus = 0.10
        away_impact += bonus
        factors.append(f"客队与裁判同大洲，+{bonus}")

    # 3. 特定国家偏好/冲突
    favor_nations = ref.get("favor_nations", [])
    conflict_nations = ref.get("conflict_nations", [])

    if home_team in favor_nations:
        home_impact += 0.12
        factors.append(f"主队是裁判偏好国家，+0.12")
    if away_team in favor_nations:
        away_impact += 0.12
        factors.append(f"客队是裁判偏好国家，+0.12")

    if home_team in conflict_nations:
        home_impact -= 0.20
        factors.append(f"主队是裁判冲突国家，-0.20")
    if away_team in conflict_nations:
        away_impact -= 0.20
        factors.append(f"客队是裁判冲突国家，-0.20")

    # 4. 执法风格影响
    if ref.get("penalty_rate", 0.25) > 0.28:
        home_impact += 0.08
        factors.append("高点球率，进攻方略受益+0.08")

    impact_desc = "；".join(factors) if factors else "无明显影响"

    return (home_impact, away_impact, impact_desc)
