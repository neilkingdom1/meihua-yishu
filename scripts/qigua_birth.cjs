#!/usr/bin/env node
"use strict";

const { spawnSync } = require("node:child_process");
const path = require("node:path");
const { Solar, Lunar } = require("./vendor/lunar-typescript.cjs");

const ZHI = ["子", "丑", "寅", "卯", "辰", "巳", "午", "未", "申", "酉", "戌", "亥"];
const GAN = ["甲", "乙", "丙", "丁", "戊", "己", "庚", "辛", "壬", "癸"];
const NAYIN = {
  "甲子": "海中金", "乙丑": "海中金", "丙寅": "炉中火", "丁卯": "炉中火",
  "戊辰": "大林木", "己巳": "大林木", "庚午": "路旁土", "辛未": "路旁土",
  "壬申": "剑锋金", "癸酉": "剑锋金", "甲戌": "山头火", "乙亥": "山头火",
  "丙子": "涧下水", "丁丑": "涧下水", "戊寅": "城墙土", "己卯": "城墙土",
  "庚辰": "白蜡金", "辛巳": "白蜡金", "壬午": "杨柳木", "癸未": "杨柳木",
  "甲申": "泉中水", "乙酉": "泉中水", "丙戌": "屋上土", "丁亥": "屋上土",
  "戊子": "霹雳火", "己丑": "霹雳火", "庚寅": "松柏木", "辛卯": "松柏木",
  "壬辰": "长流水", "癸巳": "长流水", "甲午": "沙中金", "乙未": "沙中金",
  "丙申": "山下火", "丁酉": "山下火", "戊戌": "平地木", "己亥": "平地木",
  "庚子": "壁上土", "辛丑": "壁上土", "壬寅": "金箔金", "癸卯": "金箔金",
  "甲辰": "佛灯火", "乙巳": "佛灯火", "丙午": "天河水", "丁未": "天河水",
  "戊申": "大驿土", "己酉": "大驿土", "庚戌": "钗钏金", "辛亥": "钗钏金",
  "壬子": "桑柘木", "癸丑": "桑柘木", "甲寅": "大溪水", "乙卯": "大溪水",
  "丙辰": "沙中土", "丁巳": "沙中土", "戊午": "天上火", "己未": "天上火",
  "庚申": "石榴木", "辛酉": "石榴木", "壬戌": "大海水", "癸亥": "大海水",
};

function parseArgs(argv) {
  const args = {};
  for (const item of argv) {
    const match = item.match(/^--([^=]+)=(.*)$/);
    if (match) args[match[1]] = match[2];
  }
  return args;
}

function requireInt(args, key, min, max) {
  if (!(key in args)) throw new Error(`Missing required arg --${key}=...`);
  const n = Number(args[key]);
  if (!Number.isInteger(n) || n < min || n > max) {
    throw new Error(`--${key} must be an integer between ${min} and ${max}`);
  }
  return n;
}

function normalizeGender(value) {
  if (!value) throw new Error("Missing required arg --gender=male|female|男|女");
  if (value === "男" || value.toLowerCase() === "male") return "male";
  if (value === "女" || value.toLowerCase() === "female") return "female";
  throw new Error("--gender must be male/female/男/女");
}

function zhiNum(zhi) {
  const idx = ZHI.indexOf(zhi);
  if (idx < 0) throw new Error(`Invalid 地支: ${zhi}`);
  return idx + 1;
}

function normalizeCalendar(args) {
  const calendar = (args.calendar || "solar").toLowerCase();
  if (!["solar", "lunar"].includes(calendar)) {
    throw new Error("--calendar must be solar or lunar");
  }
  return calendar;
}

function normalizeMode(args) {
  const mode = (args.mode || "lifetime").toLowerCase();
  if (!["lifetime", "question"].includes(mode)) {
    throw new Error("--mode must be lifetime or question");
  }
  return mode;
}

function buildLunarAndSolar(args) {
  if (args.now === "true") {
    const now = new Date();
    args.calendar = args.calendar || "solar";
    args.year = String(now.getFullYear());
    args.month = String(now.getMonth() + 1);
    args.day = String(now.getDate());
    args.hour = String(now.getHours());
    args.minute = String(now.getMinutes());
    args.second = String(now.getSeconds());
  }

  const year = requireInt(args, "year", 1900, 2100);
  const hour = "hour" in args ? requireInt(args, "hour", 0, 23) : 0;
  const minute = "minute" in args ? requireInt(args, "minute", 0, 59) : 0;
  const second = "second" in args ? requireInt(args, "second", 0, 59) : 0;
  const calendar = normalizeCalendar(args);

  let lunar;
  let solar;
  if (calendar === "solar") {
    const month = requireInt(args, "month", 1, 12);
    const day = requireInt(args, "day", 1, 31);
    solar = Solar.fromYmdHms(year, month, day, hour, minute, second);
    lunar = solar.getLunar();
  } else {
    const month = requireInt(args, "month", 1, 12);
    const day = requireInt(args, "day", 1, 30);
    const lunarMonth = args["leap-month"] === "true" ? -month : month;
    lunar = Lunar.fromYmdHms(year, lunarMonth, day, hour, minute, second);
    solar = lunar.getSolar();
  }
  return { calendar, lunar, solar, hour, minute, second };
}

function runPythonQigua(input) {
  const python = process.env.PYTHON || "python";
  const script = path.join(__dirname, "qigua.py");
  const argv = [
    script,
    "--year-zhi-num", String(input.yearZhiNum),
    "--lunar-month", String(input.lunarMonth),
    "--lunar-day", String(input.lunarDay),
    "--hour-zhi-num", String(input.hourZhiNum),
    "--day-gan-zhi", input.dayGanZhi,
    "--month-zhi", input.monthZhi,
  ];
  const result = spawnSync(python, argv, {
    encoding: "utf8",
    env: {
      ...process.env,
      PYTHONUTF8: "1",
      PYTHONIOENCODING: "utf-8",
    },
  });
  if (result.error) throw result.error;
  if (result.status !== 0) {
    throw new Error(result.stderr || `qigua.py exited with status ${result.status}`);
  }
  return JSON.parse(result.stdout);
}

function main() {
  const args = parseArgs(process.argv.slice(2));
  const mode = normalizeMode(args);
  const gender = args.gender ? normalizeGender(args.gender) : "";
  if (mode === "lifetime" && !gender) {
    throw new Error("Lifetime mode requires --gender=male|female|男|女");
  }
  const { calendar, lunar, solar, hour, minute, second } = buildLunarAndSolar(args);
  const ec = lunar.getEightChar();

  const lunarYearZhi = lunar.getYearZhi();
  const hourZhi = ec.getTimeZhi();
  const qiguaInput = {
    yearZhiNum: zhiNum(lunarYearZhi),
    lunarMonth: Math.abs(lunar.getMonth()),
    lunarDay: lunar.getDay(),
    hourZhiNum: zhiNum(hourZhi),
    dayGanZhi: ec.getDay(),
    monthZhi: ec.getMonthZhi(),
  };
  const qigua = runPythonQigua(qiguaInput);

  const siZhu = {
    year: ec.getYear(),
    month: ec.getMonth(),
    day: ec.getDay(),
    hour: ec.getTime(),
  };

  const output = {
    input: {
      mode,
      calendar,
      year: Number(args.year),
      month: Number(args.month),
      day: Number(args.day),
      hour,
      minute,
      second,
      gender: gender || null,
    },
    normalized: {
      solar: {
        year: solar.getYear(),
        month: solar.getMonth(),
        day: solar.getDay(),
        hour: solar.getHour(),
        minute: solar.getMinute(),
        second: solar.getSecond(),
        text: solar.toYmdHms(),
      },
      lunar: {
        year: lunar.getYear(),
        month: lunar.getMonth(),
        day: lunar.getDay(),
        isLeapMonth: lunar.getMonth() < 0,
        yearGanZhiByLunarYear: lunar.getYearInGanZhi(),
        yearGanZhiByLiChun: lunar.getYearInGanZhiByLiChun(),
        yearGanZhiExact: lunar.getYearInGanZhiExact(),
      },
      siZhu,
      naYin: {
        year: NAYIN[siZhu.year] || "",
        month: NAYIN[siZhu.month] || "",
        day: NAYIN[siZhu.day] || "",
        hour: NAYIN[siZhu.hour] || "",
      },
    },
    qiguaInput,
    qigua,
    auditNotes: [
      "公历/农历转换与干支来自 vendored lunar-typescript。",
      "梅花时间起卦取数使用农历年支、农历月、农历日、出生时支。",
      mode === "lifetime"
        ? "本次为终身卦：时间应取求测人出生时间，性别必填。"
        : "本次为问事/即时卦：时间取用户指定的问事时间，或 --now=true 的当前时间；性别不参与起卦。",
      "日柱、月支、时柱用于空亡、长生、神煞、六神与纳音补意。",
      "出生地与真太阳时未校正；如需真太阳时，应先获得出生地经度并另行校正。",
    ],
  };
  console.log(JSON.stringify(output, null, args.pretty === "false" ? 0 : 2));
}

try {
  main();
} catch (error) {
  console.error(error instanceof Error ? error.message : String(error));
  process.exit(1);
}
