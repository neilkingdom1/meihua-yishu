"""
灼见 - 梅花易数起卦算法模块

保留原扣子工作流入口，并增加 Codex skill 可直接调用的命令行入口。
"""

import argparse
import json

# 八卦序数 → 名称
BAGUA_NAME = {1: '乾', 2: '兑', 3: '离', 4: '震', 5: '巽', 6: '坎', 7: '艮', 8: '坤'}

# 八卦序数 → Unicode卦符
BAGUA_SYMBOL = {
    '乾': '☰', '兑': '☱', '离': '☲', '震': '☳',
    '巽': '☴', '坎': '☵', '艮': '☶', '坤': '☷'
}

# 八卦序数 → 二进制爻（从下到上，1=阳 0=阴）
BAGUA_YAO = {
    1: [1, 1, 1],  # 乾 ☰
    2: [1, 1, 0],  # 兑 ☱
    3: [1, 0, 1],  # 离 ☲
    4: [1, 0, 0],  # 震 ☳
    5: [0, 1, 1],  # 巽 ☴
    6: [0, 1, 0],  # 坎 ☵
    7: [0, 0, 1],  # 艮 ☶
    8: [0, 0, 0],  # 坤 ☷
}

# 六十四卦查找表 (上卦序, 下卦序) → 卦名
LIUSHISIGUA = {
    (1, 1): '乾', (1, 2): '履', (1, 3): '同人', (1, 4): '无妄', (1, 5): '姤', (1, 6): '讼', (1, 7): '遁', (1, 8): '否',
    (2, 1): '夬', (2, 2): '兑', (2, 3): '革', (2, 4): '随', (2, 5): '大过', (2, 6): '困', (2, 7): '咸', (2, 8): '萃',
    (3, 1): '大有', (3, 2): '睽', (3, 3): '离', (3, 4): '噬嗑', (3, 5): '鼎', (3, 6): '未济', (3, 7): '旅', (3, 8): '晋',
    (4, 1): '大壮', (4, 2): '归妹', (4, 3): '丰', (4, 4): '震', (4, 5): '恒', (4, 6): '解', (4, 7): '小过', (4, 8): '豫',
    (5, 1): '小畜', (5, 2): '中孚', (5, 3): '家人', (5, 4): '益', (5, 5): '巽', (5, 6): '涣', (5, 7): '渐', (5, 8): '观',
    (6, 1): '需', (6, 2): '节', (6, 3): '既济', (6, 4): '屯', (6, 5): '井', (6, 6): '坎', (6, 7): '蹇', (6, 8): '比',
    (7, 1): '大畜', (7, 2): '损', (7, 3): '贲', (7, 4): '颐', (7, 5): '蛊', (7, 6): '蒙', (7, 7): '艮', (7, 8): '剥',
    (8, 1): '泰', (8, 2): '临', (8, 3): '明夷', (8, 4): '复', (8, 5): '升', (8, 6): '师', (8, 7): '谦', (8, 8): '坤',
}

# 六十四卦Unicode卦符
LIUSHISIGUA_SYMBOL = {
    '乾': '䷀', '坤': '䷁', '屯': '䷂', '蒙': '䷃', '需': '䷄', '讼': '䷅', '师': '䷆', '比': '䷇',
    '小畜': '䷈', '履': '䷉', '泰': '䷊', '否': '䷋', '同人': '䷌', '大有': '䷍', '谦': '䷎', '豫': '䷏',
    '随': '䷐', '蛊': '䷑', '临': '䷒', '观': '䷓', '噬嗑': '䷔', '贲': '䷕', '剥': '䷖', '复': '䷗',
    '无妄': '䷘', '大畜': '䷙', '颐': '䷚', '大过': '䷛', '坎': '䷜', '离': '䷝', '咸': '䷞', '恒': '䷟',
    '遁': '䷠', '大壮': '䷡', '晋': '䷢', '明夷': '䷣', '家人': '䷤', '睽': '䷥', '蹇': '䷦', '解': '䷧',
    '损': '䷨', '益': '䷩', '夬': '䷪', '姤': '䷫', '萃': '䷬', '升': '䷭', '困': '䷮', '井': '䷯',
    '革': '䷰', '鼎': '䷱', '震': '䷲', '艮': '䷳', '渐': '䷴', '归妹': '䷵', '丰': '䷶', '旅': '䷷',
    '巽': '䷸', '兑': '䷹', '涣': '䷺', '节': '䷻', '中孚': '䷼', '小过': '䷽', '既济': '䷾', '未济': '䷿',
}

# 纳音表
NAYIN = {
    '甲子': '海中金', '乙丑': '海中金',
    '丙寅': '炉中火', '丁卯': '炉中火',
    '戊辰': '大林木', '己巳': '大林木',
    '庚午': '路旁土', '辛未': '路旁土',
    '壬申': '剑锋金', '癸酉': '剑锋金',
    '甲戌': '山头火', '乙亥': '山头火',
    '丙子': '涧下水', '丁丑': '涧下水',
    '戊寅': '城墙土', '己卯': '城墙土',
    '庚辰': '白蜡金', '辛巳': '白蜡金',
    '壬午': '杨柳木', '癸未': '杨柳木',
    '甲申': '泉中水', '乙酉': '泉中水',
    '丙戌': '屋上土', '丁亥': '屋上土',
    '戊子': '霹雳火', '己丑': '霹雳火',
    '庚寅': '松柏木', '辛卯': '松柏木',
    '壬辰': '长流水', '癸巳': '长流水',
    '甲午': '沙中金', '乙未': '沙中金',
    '丙申': '山下火', '丁酉': '山下火',
    '戊戌': '平地木', '己亥': '平地木',
    '庚子': '壁上土', '辛丑': '壁上土',
    '壬寅': '金箔金', '癸卯': '金箔金',
    '甲辰': '佛灯火', '乙巳': '佛灯火',
    '丙午': '天河水', '丁未': '天河水',
    '戊申': '大驿土', '己酉': '大驿土',
    '庚戌': '钗钏金', '辛亥': '钗钏金',
    '壬子': '桑柘木', '癸丑': '桑柘木',
    '甲寅': '大溪水', '乙卯': '大溪水',
    '丙辰': '沙中土', '丁巳': '沙中土',
    '戊午': '天上火', '己未': '天上火',
    '庚申': '石榴木', '辛酉': '石榴木',
    '壬戌': '大海水', '癸亥': '大海水',
}


def qigua(year_zhi_num, lunar_month, lunar_day, hour_zhi_num):
    """
    梅花易数时间起卦
    
    参数:
        year_zhi_num: 年支序数 (子1...亥12)
        lunar_month: 阴历月
        lunar_day: 阴历日
        hour_zhi_num: 时支序数 (子1...亥12)
    
    返回:
        dict: 包含本卦、互卦、变卦信息
    """
    total = year_zhi_num + lunar_month + lunar_day
    
    # 上卦
    shang_num = total % 8
    if shang_num == 0:
        shang_num = 8
    
    # 下卦
    xia_num = (total + hour_zhi_num) % 8
    if xia_num == 0:
        xia_num = 8
    
    # 动爻
    dong_yao = (total + hour_zhi_num) % 6
    if dong_yao == 0:
        dong_yao = 6
    
    # 本卦爻（从初爻到六爻，6个值）
    shang_yao = BAGUA_YAO[shang_num]  # 上卦3爻
    xia_yao = BAGUA_YAO[xia_num]      # 下卦3爻
    bengua_yao = xia_yao + shang_yao   # 合并为6爻 [初,二,三,四,五,六]
    
    # 互卦：本卦二三四爻为互卦下卦，三四五爻为互卦上卦
    hugua_xia = bengua_yao[1:4]   # 二三四爻
    hugua_shang = bengua_yao[2:5]  # 三四五爻
    
    # 变卦：动爻阴阳互变
    biangua_yao = bengua_yao.copy()
    biangua_yao[dong_yao - 1] = 1 - biangua_yao[dong_yao - 1]
    biangua_xia = biangua_yao[0:3]
    biangua_shang = biangua_yao[3:6]
    
    # 查卦名
    bengua_name = LIUSHISIGUA.get((shang_num, xia_num), '未知')
    
    hugua_shang_num = _yao_to_gua(hugua_shang)
    hugua_xia_num = _yao_to_gua(hugua_xia)
    hugua_name = LIUSHISIGUA.get((hugua_shang_num, hugua_xia_num), '未知')
    
    biangua_shang_num = _yao_to_gua(biangua_shang)
    biangua_xia_num = _yao_to_gua(biangua_xia)
    biangua_name = LIUSHISIGUA.get((biangua_shang_num, biangua_xia_num), '未知')
    
    return {
        '本卦': bengua_name,
        '本卦符': LIUSHISIGUA_SYMBOL.get(bengua_name, ''),
        '上卦': BAGUA_NAME[shang_num],
        '下卦': BAGUA_NAME[xia_num],
        '动爻': dong_yao,
        '互卦': hugua_name,
        '互卦符': LIUSHISIGUA_SYMBOL.get(hugua_name, ''),
        '变卦': biangua_name,
        '变卦符': LIUSHISIGUA_SYMBOL.get(biangua_name, ''),
    }


def _yao_to_gua(yao_list):
    """三爻序列转八卦序数"""
    for num, yao in BAGUA_YAO.items():
        if yao == yao_list:
            return num
    return 0


# ============ 四柱计算 ============

TIAN_GAN = ['甲', '乙', '丙', '丁', '戊', '己', '庚', '辛', '壬', '癸']
DI_ZHI = ['子', '丑', '寅', '卯', '辰', '巳', '午', '未', '申', '酉', '戌', '亥']

# 五行对应八卦
WUXING_BAGUA = {
    '金': ['乾', '兑'],
    '木': ['震', '巽'],
    '水': ['坎'],
    '火': ['离'],
    '土': ['坤', '艮'],
}

BAGUA_WUXING = {}
for wx, guas in WUXING_BAGUA.items():
    for g in guas:
        BAGUA_WUXING[g] = wx

# 十二长生表（五行×地支 → 长生状态）
# 顺序：长生、沐浴、冠带、临官、帝旺、衰、病、死、墓、绝、胎、养
CHANGSHENG_ORDER = ['长生', '沐浴', '冠带', '临官', '帝旺', '衰', '病', '死', '墓', '绝', '胎', '养']

# 五行长生起点：木起亥、火起寅、金起巳、水起申
CHANGSHENG_START = {'木': '亥', '火': '寅', '金': '巳', '水': '申'}

def _dizhi_index(zhi):
    return DI_ZHI.index(zhi)

def get_changsheng(wuxing, day_zhi):
    """
    查五行在日支的十二长生状态
    wuxing: '木'/'火'/'金'/'水'
    day_zhi: 日支地支
    土的长生随火（按强哥体系以实际断卦为准）
    """
    if wuxing == '土':
        wuxing = '火'  # 土随火，按默认处理
    
    start_zhi = CHANGSHENG_START[wuxing]
    start_idx = _dizhi_index(start_zhi)
    day_idx = _dizhi_index(day_zhi)
    
    # 从长生起点顺数到日支
    offset = (day_idx - start_idx) % 12
    return CHANGSHENG_ORDER[offset]

def get_changsheng_strength(status):
    """判断十二长生状态的力量等级"""
    if status in ['长生', '冠带', '临官', '帝旺']:
        return '旺'
    elif status in ['衰', '病', '死', '墓', '绝']:
        return '衰'
    else:  # 沐浴、胎、养
        return '平'


# ============ 空亡查法 ============

# 六甲旬 → 空亡地支
KONGWANG = {
    '甲子': ('戌', '亥'),
    '甲戌': ('申', '酉'),
    '甲申': ('午', '未'),
    '甲午': ('辰', '巳'),
    '甲辰': ('寅', '卯'),
    '甲寅': ('子', '丑'),
}

def get_kongwang(day_gan_zhi):
    """
    根据日柱干支查空亡
    day_gan_zhi: 如 '甲子'、'乙丑'
    """
    # 日柱所在旬的甲X
    gan_idx = TIAN_GAN.index(day_gan_zhi[0])
    zhi_idx = DI_ZHI.index(day_gan_zhi[1])
    
    # 找到该旬的甲X
    offset = (zhi_idx - gan_idx) % 12
    xun_gan_zhi = '甲' + DI_ZHI[offset]
    
    return KONGWANG.get(xun_gan_zhi, ('', ''))

def is_kongwang(gua_name, kongwang_zhis):
    """
    判断卦的五行是否临空亡
    根据卦名查五行，再查五行对应的地支是否在空亡中
    """
    wx = BAGUA_WUXING.get(gua_name, '')
    # 五行对应地支：金-申酉、木-寅卯、水-子亥、火-巳午、土-丑辰未戌
    WUXING_DIZHI = {
        '金': ['申', '酉'],
        '木': ['寅', '卯'],
        '水': ['子', '亥'],
        '火': ['巳', '午'],
        '土': ['丑', '辰', '未', '戌'],
    }
    gua_zhis = WUXING_DIZHI.get(wx, [])
    kong = [z for z in gua_zhis if z in kongwang_zhis]
    return kong


# ============ 神煞查法 ============

# 天乙贵人（以日干查地支）
TIANYI_GUIREN = {
    '甲': ['丑', '未'], '戊': ['丑', '未'], '庚': ['丑', '未'],
    '乙': ['子', '申'], '己': ['子', '申'],
    '丙': ['亥', '酉'], '丁': ['亥', '酉'],
    '壬': ['卯', '巳'], '癸': ['卯', '巳'],
    '辛': ['寅', '午'],
}

# 禄神（以日干查地支）
LUSHEN = {
    '甲': '寅', '乙': '卯', '丙': '巳', '戊': '巳',
    '丁': '午', '己': '午', '庚': '申', '辛': '酉',
    '壬': '亥', '癸': '子',
}

# 羊刃（以日干查地支，禄前一位/帝旺位）
YANGREN = {
    '甲': '卯', '乙': '辰', '丙': '午', '戊': '午',
    '丁': '未', '己': '未', '庚': '酉', '辛': '戌',
    '壬': '子', '癸': '丑',
}

# 文昌贵人（以日干查地支）
WENCHANG = {
    '甲': '巳', '乙': '午', '丙': '申', '戊': '申',
    '丁': '酉', '己': '酉', '庚': '亥', '辛': '子',
    '壬': '寅', '癸': '卯',
}

# 金舆（以日干查地支，禄前二位）
JINYU = {
    '甲': '辰', '乙': '巳', '丙': '未', '戊': '未',
    '丁': '申', '己': '申', '庚': '戌', '辛': '亥',
    '壬': '丑', '癸': '寅',
}

# 三合局对应（日支所属三合局）
SANHE_JU = {
    '申': '申子辰', '子': '申子辰', '辰': '申子辰',
    '寅': '寅午戌', '午': '寅午戌', '戌': '寅午戌',
    '巳': '巳酉丑', '酉': '巳酉丑', '丑': '巳酉丑',
    '亥': '亥卯未', '卯': '亥卯未', '未': '亥卯未',
}

# 驿马（三合局长生位之冲）
YIMA = {
    '申子辰': '寅', '寅午戌': '申',
    '巳酉丑': '亥', '亥卯未': '巳',
}

# 桃花/咸池（三合局沐浴位）
TAOHUA = {
    '申子辰': '酉', '寅午戌': '卯',
    '巳酉丑': '午', '亥卯未': '子',
}

# 华盖（三合局墓库位）
HUAGAI = {
    '申子辰': '辰', '寅午戌': '戌',
    '巳酉丑': '丑', '亥卯未': '未',
}

# 将星（三合局中神位）
JIANGXING = {
    '申子辰': '子', '寅午戌': '午',
    '巳酉丑': '酉', '亥卯未': '卯',
}

# 劫煞（三合局绝位）
JIESHA = {
    '申子辰': '巳', '寅午戌': '亥',
    '亥卯未': '申', '巳酉丑': '寅',
}

# 灾煞（三合局绝位后一位）
ZAISHA = {
    '申子辰': '午', '寅午戌': '子',
    '亥卯未': '酉', '巳酉丑': '卯',
}

# 天德贵人（以月支/阴历月查）
TIANDE = {
    1: '丁', 2: '申', 3: '壬', 4: '辛', 5: '亥', 6: '甲',
    7: '癸', 8: '寅', 9: '丙', 10: '乙', 11: '巳', 12: '庚',
}

# 月德贵人（以月支三合局查）
YUEDE = {
    '寅午戌': '丙', '申子辰': '壬',
    '亥卯未': '甲', '巳酉丑': '庚',
}

# 天医（月后一支）
TIANYI = {
    '子': '亥', '丑': '子', '寅': '丑', '卯': '寅',
    '辰': '卯', '巳': '辰', '午': '巳', '未': '午',
    '申': '未', '酉': '申', '戌': '酉', '亥': '戌',
}

# 天喜（春戌、夏丑、秋辰、冬未）
TIANXI = {
    '寅': '戌', '卯': '戌', '辰': '戌',     # 春
    '巳': '丑', '午': '丑', '未': '丑',     # 夏
    '申': '辰', '酉': '辰', '戌': '辰',     # 秋
    '亥': '未', '子': '未', '丑': '未',     # 冬
}


def get_shensha(day_gan_zhi, month_zhi='', gua_names=None):
    """
    查神煞
    day_gan_zhi: 日柱干支，如'甲寅'
    month_zhi: 月支地支，如'寅'
    gua_names: 需要判断的卦名列表，如['离', '坎']（上卦、下卦等）
    
    返回: dict，包含各项神煞信息
    """
    day_gan = day_gan_zhi[0]
    day_zhi = day_gan_zhi[1]
    ju = SANHE_JU.get(day_zhi, '')
    
    result = {}
    
    # === 以日干查 ===
    result['天乙贵人'] = TIANYI_GUIREN.get(day_gan, [])
    result['禄神'] = LUSHEN.get(day_gan, '')
    result['羊刃'] = YANGREN.get(day_gan, '')
    result['文昌'] = WENCHANG.get(day_gan, '')
    result['金舆'] = JINYU.get(day_gan, '')
    
    # === 以日支三合局查 ===
    if ju:
        result['驿马'] = YIMA.get(ju, '')
        result['桃花'] = TAOHUA.get(ju, '')
        result['华盖'] = HUAGAI.get(ju, '')
        result['将星'] = JIANGXING.get(ju, '')
        result['劫煞'] = JIESHA.get(ju, '')
        result['灾煞'] = ZAISHA.get(ju, '')
    
    # === 以月支查 ===
    if month_zhi:
        month_num = _dizhi_index(month_zhi) + 1
        result['天德'] = TIANDE.get(month_num, '')
        result['月德'] = YUEDE.get(ju, '') if ju else ''
        result['天医'] = TIANYI.get(month_zhi, '')
        result['天喜'] = TIANXI.get(month_zhi, '')
    
    # === 卦中五行临神煞 ===
    if gua_names:
        # 五行→地支映射
        WUXING_DIZHI = {
            '金': ['申', '酉'], '木': ['寅', '卯'],
            '水': ['子', '亥'], '火': ['巳', '午'],
            '土': ['丑', '辰', '未', '戌'],
        }
        gua_lin = {}
        for gname in gua_names:
            wx = BAGUA_WUXING.get(gname, '')
            if not wx:
                continue
            gua_zhis = WUXING_DIZHI.get(wx, [])
            lin = []
            # 检查日干查的神煞
            if any(z in gua_zhis for z in result.get('天乙贵人', [])):
                lin.append('天乙贵人')
            if result.get('禄神') in gua_zhis:
                lin.append('禄神')
            if result.get('羊刃') in gua_zhis:
                lin.append('羊刃')
            if result.get('文昌') in gua_zhis:
                lin.append('文昌')
            if result.get('金舆') in gua_zhis:
                lin.append('金舆')
            # 检查日支查的神煞
            if result.get('驿马') in gua_zhis:
                lin.append('驿马')
            if result.get('桃花') in gua_zhis:
                lin.append('桃花')
            if result.get('华盖') in gua_zhis:
                lin.append('华盖')
            if result.get('将星') in gua_zhis:
                lin.append('将星')
            if result.get('劫煞') in gua_zhis:
                lin.append('劫煞')
            if result.get('灾煞') in gua_zhis:
                lin.append('灾煞')
            if lin:
                gua_lin[gname] = lin
        result['卦临神煞'] = gua_lin
    
    return result


# ============ 六神/六兽 ============

LIUSHEN_ORDER = ['青龙', '朱雀', '勾陈', '螣蛇', '白虎', '玄武']

# 日干 → 起始六神索引
LIUSHEN_START = {
    '甲': 0, '乙': 0,  # 青龙
    '丙': 1, '丁': 1,  # 朱雀
    '戊': 2,           # 勾陈
    '己': 3,           # 螣蛇
    '庚': 4, '辛': 4,  # 白虎
    '壬': 5, '癸': 5,  # 玄武
}

LIUSHEN_JIXIONG = {
    '青龙': '吉', '朱雀': '凶', '勾陈': '平',
    '螣蛇': '凶', '白虎': '凶', '玄武': '凶',
}

LIUSHEN_XIANGYI = {
    '青龙': '喜庆、财富、婚姻、新生',
    '朱雀': '口舌是非、文书、信息',
    '勾陈': '田土、迟滞、纠葛、旧事',
    '螣蛇': '虚惊、怪异、缠绕、小人',
    '白虎': '血光、丧服、刑伤、刚烈',
    '玄武': '暗昧、欺骗、私情、失物',
}


def get_liushen(day_gan):
    """
    根据日干排列六神（从初爻到六爻）
    day_gan: 日干，如'甲'
    返回: list，6个元素，对应初爻到六爻的六神名
    """
    start_idx = LIUSHEN_START.get(day_gan, 0)
    return [LIUSHEN_ORDER[(start_idx + i) % 6] for i in range(6)]


def get_liushen_detail(day_gan):
    """
    返回六神详细配列（含吉凶和象意）
    """
    liushen = get_liushen(day_gan)
    return [
        {
            '爻位': f'第{i+1}爻',
            '六神': ls,
            '吉凶': LIUSHEN_JIXIONG.get(ls, ''),
            '象意': LIUSHEN_XIANGYI.get(ls, ''),
        }
        for i, ls in enumerate(liushen)
    ]


# ============ 完整断卦辅助 ============

def qigua_full(year_zhi_num, lunar_month, lunar_day, hour_zhi_num, day_gan_zhi='', month_zhi=''):
    """
    起卦 + 四值十二长生 + 空亡 + 神煞 + 六神 一站式输出
    day_gan_zhi: 日柱干支，如'甲寅'，用于查空亡、十二长生、神煞
    month_zhi: 月支地支，如'寅'，用于查天德/月德/天医/天喜
    """
    result = qigua(year_zhi_num, lunar_month, lunar_day, hour_zhi_num)
    
    if day_gan_zhi:
        day_zhi = day_gan_zhi[1]
        day_gan = day_gan_zhi[0]
        
        # 上下卦十二长生。这里只输出卦象素材，不在算法层强定体用。
        shang_wuxing = BAGUA_WUXING.get(result['上卦'], '')
        xia_wuxing = BAGUA_WUXING.get(result['下卦'], '')
        
        if shang_wuxing:
            cs = get_changsheng(shang_wuxing, day_zhi)
            result['上卦长生'] = cs
            result['上卦力量'] = get_changsheng_strength(cs)
        
        if xia_wuxing:
            cs = get_changsheng(xia_wuxing, day_zhi)
            result['下卦长生'] = cs
            result['下卦力量'] = get_changsheng_strength(cs)
        
        # 空亡
        kw = get_kongwang(day_gan_zhi)
        result['空亡地支'] = kw
        
        shang_kong = is_kongwang(result['上卦'], kw)
        xia_kong = is_kongwang(result['下卦'], kw)
        result['上卦临空'] = shang_kong
        result['下卦临空'] = xia_kong
        
        # 神煞
        gua_names = [result['上卦'], result['下卦']]
        # 互卦也查
        hugua_shang = result.get('互卦', '')
        if hugua_shang:
            # 从互卦名反查上下卦比较复杂，此处暂只查上下卦
            pass
        shensha = get_shensha(day_gan_zhi, month_zhi, gua_names)
        result['神煞'] = shensha
        
        # 六神
        liushen = get_liushen_detail(day_gan)
        result['六神'] = liushen
        # 标注动爻所临六神
        dong = result['动爻']
        if 1 <= dong <= 6:
            result['动爻六神'] = liushen[dong - 1]
    
    return result


# ============ 扣子工作流代码节点入口 ============

async def main(args: dict) -> dict:
    """
    扣子工作流代码节点入口
    
    输入变量（在节点配置中定义，试运行时需手动填入测试值）：
    - year_zhi_num: Number  年支序数，子1丑2寅3卯4辰5巳6午7未8申9酉10戌11亥12
    - lunar_month:  Number  阴历月（1-12）
    - lunar_day:    Number  阴历日（1-30）
    - hour_zhi_num: Number  时支序数，子1丑2寅3卯4辰5巳6午7未8申9酉10戌11亥12
    - day_gan_zhi:  String  日柱干支，如 "甲寅"
    - month_zhi:    String  月支地支，如 "寅"
    
    试运行示例值（2026年5月23日 阴历四月初七 巳时）：
    year_zhi_num = 3（午年=7，自己按实际改）
    lunar_month = 4
    lunar_day = 7
    hour_zhi_num = 6（巳时）
    day_gan_zhi = "辛酉"
    month_zhi = "巳"
    """
    year_zhi_num = args.get("year_zhi_num", 3)
    lunar_month = args.get("lunar_month", 4)
    lunar_day = args.get("lunar_day", 7)
    hour_zhi_num = args.get("hour_zhi_num", 6)
    day_gan_zhi = args.get("day_gan_zhi", "辛酉")
    month_zhi = args.get("month_zhi", "巳")
    
    result = qigua_full(year_zhi_num, lunar_month, lunar_day, hour_zhi_num, day_gan_zhi, month_zhi)
    
    # 神煞和六神中的dict/list需转为可序列化格式
    output = {}
    for k, v in result.items():
        if isinstance(v, (dict, list, str, int, float, bool)) or v is None:
            output[k] = v
        elif isinstance(v, tuple):
            output[k] = list(v)
        else:
            output[k] = str(v)
    
    return {"result": output}


def _validate_range(name, value, low, high):
    if value < low or value > high:
        raise ValueError(f"{name} must be between {low} and {high}, got {value}")


def _serializable(result):
    output = {}
    for k, v in result.items():
        if isinstance(v, (dict, list, str, int, float, bool)) or v is None:
            output[k] = v
        elif isinstance(v, tuple):
            output[k] = list(v)
        else:
            output[k] = str(v)
    return output


def run_cli():
    parser = argparse.ArgumentParser(
        description="梅花易数时间起卦：按农历年月日时取上卦、下卦、动爻，并输出 JSON。"
    )
    parser.add_argument("--year-zhi-num", type=int, required=True, help="年支序数：子1 丑2 寅3 卯4 辰5 巳6 午7 未8 申9 酉10 戌11 亥12")
    parser.add_argument("--lunar-month", type=int, required=True, help="农历月，1-12")
    parser.add_argument("--lunar-day", type=int, required=True, help="农历日，1-30")
    parser.add_argument("--hour-zhi-num", type=int, required=True, help="时支序数：子1 丑2 寅3 卯4 辰5 巳6 午7 未8 申9 酉10 戌11 亥12")
    parser.add_argument("--day-gan-zhi", default="", help="可选：日柱干支，如 甲寅。提供后输出空亡、长生、神煞、六神。")
    parser.add_argument("--month-zhi", default="", help="可选：月支，如 寅。配合日柱输出月系神煞。")
    parser.add_argument("--pretty", action="store_true", help="格式化 JSON 输出")
    args = parser.parse_args()

    _validate_range("year-zhi-num", args.year_zhi_num, 1, 12)
    _validate_range("lunar-month", args.lunar_month, 1, 12)
    _validate_range("lunar-day", args.lunar_day, 1, 30)
    _validate_range("hour-zhi-num", args.hour_zhi_num, 1, 12)

    if args.day_gan_zhi and (len(args.day_gan_zhi) != 2 or args.day_gan_zhi[0] not in TIAN_GAN or args.day_gan_zhi[1] not in DI_ZHI):
        raise ValueError("--day-gan-zhi must be a valid two-character gan-zhi, e.g. 甲寅")
    if args.month_zhi and args.month_zhi not in DI_ZHI:
        raise ValueError("--month-zhi must be one of 子丑寅卯辰巳午未申酉戌亥")

    result = qigua_full(
        args.year_zhi_num,
        args.lunar_month,
        args.lunar_day,
        args.hour_zhi_num,
        args.day_gan_zhi,
        args.month_zhi,
    )
    print(json.dumps(_serializable(result), ensure_ascii=False, indent=2 if args.pretty else None))


if __name__ == "__main__":
    run_cli()
