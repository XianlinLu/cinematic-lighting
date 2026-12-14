#!/usr/bin/env python3
"""Expand a lighting plan into standalone shot prompts. UTF-8 JSON in and out."""
import argparse
import json
import sys
from pathlib import Path


def require(ok, message):
    if not ok:
        raise ValueError(message)


def line(obj, key, where):
    value = obj.get(key)
    require(isinstance(value, str) and value.strip(), f"{where}.{key} 需要非空文本")
    return value


def unique_keys(pairs):
    obj = {}
    for key, value in pairs:
        require(key not in obj, f"JSON 键名重复 {key}")
        obj[key] = value
    return obj


def assemble(plan):
    require(isinstance(plan, dict), "顶层需要 JSON 对象")
    grade = line(plan, "grade", "plan")
    texture = line(plan, "texture", "plan")
    scenes, shots = plan.get("scenes"), plan.get("shots")
    require(isinstance(scenes, dict) and scenes, "scenes 需要非空场景字典")
    require(isinstance(shots, list) and shots, "shots 需要有序的非空数组")
    for scene_id, scene in scenes.items():
        require(isinstance(scene, dict), f"{scene_id} 缺场景定义")
        line(scene, "base", scene_id)
        states = scene.get("states")
        require(isinstance(states, dict) and states, f"{scene_id} 缺少 states")
        for state in states:
            line(states, state, scene_id)
        if scene.get("ref_image") is not None:
            line(scene, "ref_image", scene_id)

    seen, last, result = set(), {}, []
    cursor = 0
    for i, shot in enumerate(shots):
        require(isinstance(shot, dict), f"shots[{i}] 需要一个对象")
        sid = line(shot, "id", f"shots[{i}]")
        require(sid not in seen, f"镜号重复 {sid}")
        seen.add(sid)
        require("lighting" not in shot and "prompt" not in shot, f"{sid} 输入已含派生字段 lighting 或 prompt")
        room = line(shot, "scene", sid)
        require(room in scenes, f"{sid} 未知场景 {room}")
        scene = scenes[room]
        states = scene["states"]
        begin, end = shot.get("start_ms"), shot.get("end_ms")
        require(type(begin) is int and type(end) is int and end > begin,
                f"{sid} 时间需为整数毫秒，终点晚于起点")
        require(begin == cursor, f"{sid} 时间线有空隙或重叠，应始于 {cursor} ms")
        cursor = end
        a, b = line(shot, "in", sid), line(shot, "out", sid)
        require(a in states and b in states, f"{sid} 未声明光照状态 {a} / {b}")
        if room in last and a != last[room]:
            raise ValueError(f"{sid} 光照不连续，{room} 上次结束于 {last[room]}，本镜始于 {a}")
        last[room] = b
        detail = line(shot, "shot_add", sid)
        action = line(shot, "action", sid)
        change = shot.get("change")
        if change is not None:
            line(shot, "change", sid)
        require(a == b or change and change.strip() not in ("无", "不变", "稳态"),
                f"{sid} 光照状态变化需要 change 说明")
        codes = shot.get("codes", [])
        require(isinstance(codes, list) and all(type(c) is int and 1 <= c <= 52 for c in codes),
                f"{sid} codes 必须是 1 到 52 的技法号数组")
        ref = shot.get("ref_image", scene.get("ref_image"))
        if ref is not None:
            require(isinstance(ref, str) and ref.strip(), f"{sid} ref_image 需要文件名或 null")
        lighting = dict(scene_base=scene["base"], shot_add=detail,
                        change=change or "照明保持稳定。", ref_image=ref, codes=codes,
                        start_state=states[a], end_state=states[b], grade=grade, texture=texture)
        seconds, millis = divmod(end - begin, 1000)
        length = f"{seconds}.{millis:03d}".rstrip("0").rstrip(".")
        lines = [f"镜头时长 {length} 秒。", action]
        if ref:
            lines.append(f"参考《{ref}》的空间光位，开场与变化按下文执行。")
        lines.extend([scene["base"], "起始光线｜" + states[a], detail,
                      lighting["change"]])
        if change:
            lines.append("结束光线｜" + states[b])
        lines.extend([grade, texture])
        result.append(dict(shot, lighting=lighting, prompt="\n".join(lines)))
    return dict(plan, shots=result)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("plan", type=Path)
    args = parser.parse_args()
    try:
        plan = json.loads(args.plan.read_text(encoding="utf-8-sig"), object_pairs_hook=unique_keys,
                          parse_constant=reject_constant)
        output = assemble(plan)
        print(json.dumps(output, ensure_ascii=False, indent=2, allow_nan=False))
    except (OSError, ValueError) as err:
        print(f"检查未通过 — {err}", file=sys.stderr)
        return 2
    return 0


def reject_constant(value):
    raise ValueError(f"无效的 JSON 数值 {value}")


if __name__ == "__main__":
    sys.exit(main())
