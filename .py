import os
import re

# ================= إعدادات المسارات =================
# النقطة (.) تعني المجلد الحالي الذي تعمل فيه السكربت الآن
# تأكد أن ملفات .txt موجودة بجانب هذا السكربت تماماً
WORK_DIR = "."

# أسماء الملفات المدخلة
FILE_PLAT_LIST = "Plat_Game_Names_List.txt"
FILE_NON_PLAT_LIST = "Non_Plat_Game_Names_List.txt"
FILE_PLAT_STATS = "Plat_Sets_Progress.txt"
FILE_NON_PLAT_STATS = "Non_Plat_Sets_Progress.txt"

# اسم الملف المخرج
OUTPUT_README = "README.md"

# ================= نص المقدمة والخاتمة =================
HEADER_TEXT = """# PS Vita Trophy Packs

> *"Collected, processed, and organized using a custom-built tool developed by* > ***The Immortal Emperor – The Manipulator of Humans – The One and The Only Vampire***."

---

## 📦 About This Archive

This is a carefully organized archive of **PlayStation Vita trophy files**, categorized into precise sets to maximize efficiency.

* **Platinum Sets:** Each set contains exactly **50 Platinum trophies**.
* **Standard Sets:** Organized collections for games without platinum trophies.
* **Current Count:** The collection currently holds over **1,859 Platinum Trophies**.
* **Preservation:** This collection is the result of personal effort and long-term preservation work. *Some trophies may be missing as we do not currently own all of them.*

---

## 📊 Collection Statistics & Progress
"""

AVAILABILITY_TEXT = """
---

## 💾 Availability

### 🔹 GitHub Repository
The trophies are available directly within this GitHub repository for browsing and reference.

### 🔹 Google Drive
**Note:** A Google Drive download link is **not available** for this collection.

---

## Contributions

If you possess trophies that are missing from this archive, **any contribution or assistance is greatly appreciated**.

> *Together, we preserve what time attempts to erase.*
"""

def parse_game_list(file_path):
    """تحويل ملف قائمة الألعاب إلى قاموس {Set 1: [games...], Set 2: [...]}"""
    sets_content = {}
    current_set = None
    
    if not os.path.exists(file_path):
        print(f"تنبيه: ملف القائمة غير موجود: {file_path}")
        return {}

    with open(file_path, 'r', encoding='utf-8') as f:
        lines = f.readlines()
        
    for line in lines:
        line = line.strip()
        if not line:
            continue
            
        # اكتشاف بداية السيت: === Set 1 ===
        match = re.search(r"=== (.*?) ===", line)
        if match:
            current_set = match.group(1).strip() # "Set 1"
            sets_content[current_set] = []
        elif current_set:
            sets_content[current_set].append(line)
            
    return sets_content

def create_table_section(title, description, stats_file, game_content_dict, is_platinum=True):
    """إنشاء قسم الجدول والقوائم المنسدلة"""
    markdown = f"\n### {title}\n*{description}*\n\n"
    
    # رأس الجدول
    if is_platinum:
        markdown += "| Set Number | Total Trophies | Total Platinums | Game List |\n"
        markdown += "| :---: | :---: | :---: | :---: |\n"
    else:
        markdown += "| Set Number | Total Trophies | Game List |\n"
        markdown += "| :---: | :---: | :---: |\n"
        
    # === التصحيح هنا: إرجاع قيمتين حتى لو الملف مفقود ===
    if not os.path.exists(stats_file):
        print(f"تنبيه: ملف الإحصائيات غير موجود: {stats_file}")
        return markdown + "\n*(Stats file missing)*\n", []

    rows = []
    sets_order = [] 

    with open(stats_file, 'r', encoding='utf-8') as f:
        for line in f:
            if " - " not in line: continue
            
            # تحليل السطر
            parts = line.split(' - ')
            set_name = parts[0].strip() # Set 1
            trophies = parts[1].replace('"', '').replace(' Trophies', '').strip()
            
            sets_order.append(set_name)
            
            # زر القائمة المنسدلة
            details_link = f"<details><summary>View Games</summary>See list below</details>"

            if is_platinum:
                # قد يختلف طول السطر إذا كان هناك بلاتينيوم أو لا
                if len(parts) > 2:
                    platinums = parts[2].replace('"', '').replace(' Platinums', '').strip()
                else:
                    platinums = "0"
                row = f"| **{set_name}** | {trophies} | {platinums} | {details_link} |"
            else:
                row = f"| **{set_name}** | {trophies} | {details_link} |"
            
            rows.append(row)

    markdown += "\n".join(rows)
    markdown += "\n\n"
    
    return markdown, sets_order

def create_detailed_list_section(sets_order, game_content_dict, title_prefix):
    """إنشاء القوائم المنسدلة بالتفصيل"""
    markdown = ""
    if not sets_order:
        return markdown

    for set_name in sets_order:
        # البحث عن محتوى هذا السيت في القاموس
        games = game_content_dict.get(set_name, ["(No games listed or ID mismatch)"])
        games_text = "\n".join(games)
        
        display_name = f"{title_prefix} {set_name}"
        
        markdown += f"<details>\n<summary><strong>📂 {display_name} (Click to Expand)</strong></summary>\n\n"
        markdown += "```text\n"
        markdown += games_text
        markdown += "\n```\n</details>\n\n"
        
    return markdown

def main():
    print("--- جاري دمج الملفات وإنشاء README.md ---")
    print(f"مسار العمل الحالي: {os.path.abspath(WORK_DIR)}")
    
    # تحديد المسارات الكاملة
    path_plat_list = os.path.join(WORK_DIR, FILE_PLAT_LIST)
    path_non_plat_list = os.path.join(WORK_DIR, FILE_NON_PLAT_LIST)
    path_plat_stats = os.path.join(WORK_DIR, FILE_PLAT_STATS)
    path_non_plat_stats = os.path.join(WORK_DIR, FILE_NON_PLAT_STATS)

    # 1. قراءة محتويات قوائم الألعاب
    plat_games = parse_game_list(path_plat_list)
    non_plat_games = parse_game_list(path_non_plat_list)
    
    final_markdown = HEADER_TEXT
    
    # 2. قسم البلاتينيوم (الجدول)
    plat_table_md, plat_order = create_table_section(
        "🏆 Platinum Collection (Sets of 50)",
        "Total progress of trophies and platinum counts per set.",
        path_plat_stats,
        plat_games,
        is_platinum=True
    )
    final_markdown += plat_table_md
    
    # 3. قسم العادي (الجدول)
    non_plat_table_md, non_plat_order = create_table_section(
        "📂 Standard Collection (Non-Platinum)",
        "Sets containing games without Platinum trophies.",
        path_non_plat_stats,
        non_plat_games,
        is_platinum=False
    )
    final_markdown += non_plat_table_md
    
    final_markdown += "---\n\n## 📜 Detailed Game Lists\n\nClick on the arrows below to reveal the full list of games contained in each set.\n\n"
    
    # 4. تفاصيل البلاتينيوم (القوائم)
    final_markdown += "### 💎 Platinum Sets Content\n\n"
    final_markdown += create_detailed_list_section(plat_order, plat_games, "")
    
    final_markdown += "---\n\n"

    # 5. تفاصيل العادي (القوائم)
    final_markdown += "### 📁 Standard Sets Content\n\n"
    final_markdown += create_detailed_list_section(non_plat_order, non_plat_games, "Standard")
    
    # 6. الخاتمة
    final_markdown += AVAILABILITY_TEXT
    
    # حفظ الملف
    output_path = os.path.join(WORK_DIR, OUTPUT_README)
    try:
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(final_markdown)
        print(f"\n[تم بنجاح] تم إنشاء الملف: {output_path}")
    except Exception as e:
        print(f"\n[خطأ] فشل حفظ الملف: {e}")

if __name__ == "__main__":
    main()