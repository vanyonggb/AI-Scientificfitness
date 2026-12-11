"""Backend AI services for Modules 5-8:
5. AI Visual Form Check & Corrective Drill Generator
6. Community Online Running Challenges & Multi-Style UGC Copywriter
7. Intelligent Fitness Gear Advisor
8. Contextual AI Membership Conversion Popups
"""

from __future__ import annotations

from typing import Any


# ==============================================================================
# Module 5: AI Visual Form Check (Squat / Bench / Deadlift)
# ==============================================================================
def analyze_exercise_form(
    exercise_name: str = "深蹲",
    pose_findings: list[str] | None = None,
) -> dict[str, Any]:
    findings = pose_findings or ["膝盖内扣", "背部略微弯曲", "下蹲深度不够"]
    joined = " ".join(findings)

    errors: list[dict[str, str]] = []
    drills: list[dict[str, str]] = []

    if any(k in joined for k in ("内扣", "外翻", "膝")):
        errors.append({
            "title": "膝盖内扣（膝外翻）",
            "description": "下蹲及起身发力阶段双膝向内塌陷",
            "hazard": "长期负重易引发膝关节内侧副韧带拉伤与髌股关节过度磨损",
            "correction": "双脚略外展 15°-30°，发力时主动想象“双脚向两侧拧开地板”，让膝盖始终对准第 2-3 脚趾方向。",
        })
        drills.append({
            "name": "弹力带螃蟹步（激活臀中肌）",
            "prescription": "3 组 × 每侧 12 步 · 组间休 45 秒",
            "purpose": "强化髋外展肌群，从根源消除深蹲膝盖内扣。",
        })

    if any(k in joined for k in ("弯", "弓背", "腰", "背")):
        errors.append({
            "title": "躯干前倾与背部略微弯曲",
            "description": "底部核心失稳，胸椎/腰椎出现轻微圆弧弓背",
            "hazard": "负重直接转化为腰椎剪切力，显著增加腰肌劳损与椎间盘突出风险",
            "correction": "下蹲前深吸气向腹部 360° 充气收紧核心（腹内压），挺胸沉肩锁定脊柱中立位，必要时先减重 15%。",
        })
        drills.append({
            "name": "哑铃高脚杯箱式深蹲",
            "prescription": "3 组 × 10 次 · 离心慢放 3 秒",
            "purpose": "胸前前置负重自然纠正躯干挺直，利用箱体建立安全深度与脊柱中立本体感觉。",
        })

    if any(k in joined for k in ("深度", "浅", "不到位", "平行")):
        errors.append({
            "title": "下蹲深度不够",
            "description": "髋关节未下沉至与膝盖齐平或略低于膝盖水平",
            "hazard": "臀大肌与腘绳肌募集不足，压力过度集中于膝盖前侧与股四头肌",
            "correction": "适当加宽站距或在脚后跟垫 1-2cm 杠铃片改善踝背屈受限，控速下蹲至大腿至少平行地面。",
        })
        if len(drills) < 2:
            drills.append({
                "name": "踝关节靠墙顶膝松解 + 垫脚跟徒手深蹲",
                "prescription": "3 组 × 12 次",
                "purpose": "打开踝背屈活动度，轻松实现无痛全幅度深蹲。",
            })

    if not errors:
        errors.append({
            "title": "整体动作轨迹较稳健，可优化离心节奏",
            "description": f"当前 {exercise_name} 未检测到明显高危代偿",
            "hazard": "下放过快会减少机械张力并增加底部关节冲击",
            "correction": "尝试 2-3 秒匀速离心下放，底部短暂控稳 0.5 秒后再爆发推起。",
        })

    if len(drills) < 2:
        drills.append({
            "name": "死虫式核心抗伸展练习",
            "prescription": "3 组 × 每侧 10 次",
            "purpose": "提升复合动作全程的腹内压与核心刚性。",
        })

    formatted_lines = []
    for i, err in enumerate(errors, start=1):
        formatted_lines.append(
            f"⚠️ 错误点 {i}：{err['description']} -> {err['hazard']} -> {err['correction']}"
        )
    drill_str = "；".join(f"{d['name']}（{d['prescription']}）" for d in drills[:2])
    formatted_lines.append(f"💡 推荐练习：{drill_str}")

    return {
        "exercise_name": exercise_name,
        "pose_findings": findings,
        "errors": errors,
        "recommended_drills": drills[:2],
        "formatted_report": "\n".join(formatted_lines),
    }


# ==============================================================================
# Module 6: Community Running Challenges & UGC Copywriting
# ==============================================================================
RUNNING_CHALLENGES = [
    {
        "id": "challenge_21d_pace",
        "title": "🔥 《21 天“配速进化论”挑战赛：敢不敢把借口甩在 5 公里后？》",
        "participants": 12480,
        "badge": "破风进化勋章",
        "rules": "活动期间（14-21天），报名即自动同步里程。单次跑步满 2 公里（配速不限，户外跑/跑步机均可）即视为当日打卡成功；累计满 7 天解锁「破风电子勋章」，满 10 天且总里程达 30 公里即可瓜分限定周边与会员时长福利！科学奔跑，记得跑前热身、跑后拉伸。",
    },
    {
        "id": "challenge_night_50k",
        "title": "🌙 《城市夜跑追光计划：累计跑满 50KM，点亮你的专属勋章！》",
        "participants": 8930,
        "badge": "城市追光者勋章",
        "rules": "14 天内累计完成 50 公里夜跑或任意时段跑步，每次同步满 2 公里即可计入进度。完成挑战解锁限定动态头像框与 AI 陪跑专属语音包，量力而行、注意夜间反光安全。",
    },
    {
        "id": "challenge_14d_blindbox",
        "title": "⚡ 《拒绝摆烂！14 天“跑赢昨天的自己”盲盒打卡赛，完赛抽限定跑鞋》",
        "participants": 15620,
        "badge": "反摆烂战士勋章",
        "rules": "连续 14 天内完成任意 10 天跑步打卡（单次 ≥2km），每完成 3 次打卡可开启 1 次运动盲盒（含蛋白粉试用装、AI 会员体验卡），全部完赛自动进入限定跑鞋抽奖池！",
    },
]


def generate_ugc_captions(distance_km: float = 5.0, pace: str = "6'15\"", avg_hr: int = 146) -> list[dict[str, str]]:
    return [
        {
            "style": "励志型",
            "text": f"没有白流的一滴汗，今日 {distance_km} 公里打卡完成！比上周配速又快了一点点，原来坚持真的会上瘾🏃‍♂️✨",
        },
        {
            "style": "幽默型",
            "text": f"跑前：我是谁我在哪我为什么要折磨自己？跑完 {distance_km}km：真香！多巴胺已到账，今晚加个鸡腿不过分吧🍗🤣",
        },
        {
            "style": "凡尔赛型",
            "text": f"唉，本来只是下楼拿个快递，一不小心顺脚跑了个 {distance_km} 公里，平均心率居然才 {avg_hr}，这体能真是没谁了😌💨",
        },
        {
            "style": "科学数据党型",
            "text": f"今日科学有氧打卡：{distance_km}km｜配速 {pace}｜平均心率 {avg_hr}bpm。稳稳锁住 Zone 2 燃脂区间，用数据把脂肪谈走📊🔥",
        },
        {
            "style": "松弛治愈型",
            "text": f"耳机里放着喜欢的歌，吹着晚风慢跑 {distance_km} 公里。不卷配速，只享受和自己独处的放空时刻🌙🌿",
        },
    ]


# ==============================================================================
# Module 7: Intelligent Fitness Gear Advisor
# ==============================================================================
GEAR_CATALOG = [
    {
        "id": "thick_yoga_mat",
        "name": "加厚防滑瑜伽垫 (10mm 高回弹 TPE)",
        "price": 129,
        "tags": ["hiit", "yoga", "knee_protect"],
        "url": "{{URL_THICK_YOGA_MAT}}",
        "highlight": "10mm 缓冲减震 + 双面防滑纹，吸收 HIIT 跳跃落地冲击，同时稳固支撑瑜伽体式",
    },
    {
        "id": "patellar_strap",
        "name": "专业运动护膝髌骨带",
        "price": 69,
        "tags": ["hiit", "running", "knee_protect"],
        "url": "{{URL_PATELLAR_STRAP}}",
        "highlight": "硅胶缓震垫精准加压固定髌腱，减少跳跃/深蹲时膝盖前侧反复牵拉不适",
    },
    {
        "id": "basic_yoga_mat",
        "name": "标准入门瑜伽垫 (6mm)",
        "price": 79,
        "tags": ["yoga"],
        "url": "{{URL_BASIC_YOGA_MAT}}",
        "highlight": "轻便易收纳，适合纯静力瑜伽与拉伸",
    },
    {
        "id": "smart_jump_rope",
        "name": "智能计数无绳/有绳两用跳绳",
        "price": 99,
        "tags": ["cardio", "fat_loss"],
        "url": "{{URL_SMART_JUMP_ROPE}}",
        "highlight": "自动同步小程序燃脂数据，居家高效有氧",
    },
    {
        "id": "foam_roller",
        "name": "高密度肌筋膜放松泡沫轴",
        "price": 59,
        "tags": ["recovery", "yoga", "hiit"],
        "url": "{{URL_FOAM_ROLLER}}",
        "highlight": "缓解股四头肌与髂胫束紧张，间接减轻膝关节压力",
    },
    {
        "id": "whey_protein",
        "name": "分离乳清蛋白粉 (低脂低乳糖)",
        "price": 239,
        "tags": ["nutrition", "hypertrophy", "fat_loss"],
        "url": "{{URL_WHEY_PROTEIN}}",
        "highlight": "每勺 24g 优质蛋白，训练后 30 分钟快速补充",
    },
]


def recommend_fitness_gear(
    recent_habits: str = "每周 3 次居家 HIIT，2 次瑜伽",
    discomfort: str = "最近膝盖有点不适",
) -> dict[str, Any]:
    knee_issue = any(k in discomfort for k in ("膝", "髌", "跳", "落地"))
    if knee_issue:
        picked_ids = ["thick_yoga_mat", "patellar_strap", "foam_roller"]
        pitch = (
            f"看到你保持着「{recent_habits}」的自律节奏，真的超棒！不过你提到{discomfort}，这个身体信号一定别硬扛——"
            "居家做 HIIT 时频繁的开合跳、波比跳，如果地面偏硬或垫子太薄，落地冲击力会直接传导到膝关节。\n\n"
            "像朋友一样给你挑了两件最能救急的小装备：\n"
            "1. **加厚防滑瑜伽垫**：既能稳稳撑住每周 2 次瑜伽，10mm 高回弹材质还能在 HIIT 落地时吸收大部分冲击力，给膝盖加一层缓冲垫。\n"
            "2. **专业运动护膝髌骨带**：下蹲或跳跃时能适度加压固定髌腱，减少反复牵拉带来的酸胀感（当然，若出现持续刺痛建议先暂停跳跃动作哦）。"
        )
    else:
        picked_ids = ["foam_roller", "whey_protein", "smart_jump_rope"]
        pitch = (
            f"你最近「{recent_habits}」的训练频率很稳！为了让你恢复更快、训练效果翻倍，"
            "优先推荐用泡沫轴做好练后放松，并配合高纯度乳清蛋白补齐每日蛋白质缺口。"
        )

    recommended = [g for g in GEAR_CATALOG if g["id"] in picked_ids]
    recommended.sort(key=lambda x: picked_ids.index(x["id"]))
    return {
        "recent_habits": recent_habits,
        "discomfort": discomfort,
        "pitch": pitch,
        "recommended_products": recommended,
        "full_catalog": GEAR_CATALOG,
    }


# ==============================================================================
# Module 8: Contextual AI Membership Conversion Popups
# ==============================================================================
MEMBERSHIP_SCENES: dict[str, dict[str, Any]] = {
    "missed_3_days": {
        "scene": "missed_3_days",
        "trigger_label": "连续 3 天未按计划训练",
        "badge": "AI 动态重排",
        "title": "计划断了 3 天？别自责，让 AI 帮你无缝重启！",
        "benefits": [
            "拒绝“硬补进度”导致拉伤，自动按缺席天数顺延或浓缩为高效全身精华课",
            "结合你的近期恢复状态，智能微调重量与组数，零压力重回正轨",
        ],
        "cta_text": "立即开启 AI 动态调优（首月特惠）",
    },
    "fat_loss_post": {
        "scene": "fat_loss_post",
        "trigger_label": "社区晒出减脂对比照",
        "badge": "AI 营养师护航",
        "title": "蜕变太惊艳！下一阶段，让「拍照算热量」助你锁住好身材",
        "benefits": [
            "三分练七分吃，越到平台期饮食控卡越关键",
            "随手一拍秒算热量、隐形用油与蛋白质缺口，精准控脂不反弹",
        ],
        "cta_text": "解锁 AI 饮食拍照分析 →",
    },
    "advanced_course": {
        "scene": "advanced_course",
        "trigger_label": "查看高阶训练课程",
        "badge": "AI 视觉私教纠错",
        "title": "解锁高阶动作，别让“发力代偿”毁了你的努力",
        "benefits": [
            "大重量深蹲/卧推细节决定成败，膝盖内扣、圆背自己往往察觉不到",
            "上传动作视频即可获得 AI 生物力学逐帧纠错 + 2 个专属辅助练习",
        ],
        "cta_text": "升级 AI 会员，带私教一起练",
    },
}


def get_membership_popup(scene: str = "missed_3_days") -> dict[str, Any]:
    return MEMBERSHIP_SCENES.get(scene, MEMBERSHIP_SCENES["missed_3_days"])
