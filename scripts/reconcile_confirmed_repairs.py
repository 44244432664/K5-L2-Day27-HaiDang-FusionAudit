"""Reconcile explicit human confirmations with saved CVAT repairs.

No images are read and no detector is run. Raw annotations stay in local/.
"""
from pathlib import Path
from datetime import datetime, timezone, timedelta
import csv
import json
import re
import shutil

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'ket-qua'
LOCAL=ROOT/'local/human-review'

def rows(path):
    with path.open(encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f))

def csv_write(path,data):
    with path.open('w',encoding='utf-8',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=list(data[0]),lineterminator='\n');writer.writeheader();writer.writerows(data)

def save(path,text):path.write_bytes(text.replace('\r\n','\n').encode('utf-8'))

def tracks(a):return {t['attributes'][0]['value']:t for t in a['tracks']}

def main():
    receipt=json.loads((LOCAL/'requested_repairs_receipt.json').read_text(encoding='utf-8-sig'))
    before=json.loads((LOCAL/'before_requested_repairs.json').read_text(encoding='utf-8-sig'))
    after=json.loads((LOCAL/'after_requested_repairs.json').read_text(encoding='utf-8-sig'))
    assert receipt['readback_exact'] and receipt['other_tracks_unchanged']
    assert all(j['state']=='completed' for j in after['jobs'])
    changed=0
    for jid in ['55','56','57','58','59']:
        old=tracks(before[jid]);new=tracks(after['annotations'][jid]);assert set(old)==set(new)
        for tid,t in old.items():
            a={s['frame']:s for s in t['shapes']};b={s['frame']:s for s in new[tid]['shapes']};assert set(a)==set(b)
            for frame,s in a.items():
                dest=b[frame];assert s['id']==dest['id'] and s['outside']==dest['outside']
                expected=s['points']
                if jid=='57' and tid=='2' and 6<=frame<=9:
                    expected=list(expected);expected[5]=next(x for x in old['10']['shapes'] if x['frame']==frame)['points'][5]
                if (jid=='57' and tid in ['4','6'] and frame>=12) or (jid=='59' and tid in ['3','8'] and frame>=15):
                    other=({'4':'6','6':'4'} if jid=='57' else {'3':'8','8':'3'})[tid]
                    expected=next(x for x in old[other]['shapes'] if x['frame']==frame)['points']
                assert dest['points']==expected,(jid,tid,frame)
                changed += s['points']!=dest['points']
    assert changed==30,changed

    backup=ROOT/'local/confirmed-repairs-doc-backup'
    candidates=list(OUT.glob('*.md'))+list(OUT.glob('*.csv'))+[OUT/'present.pdf',ROOT/'TEAM.md',ROOT/'CP.md']+list((ROOT/'report/team').glob('*.md'))
    for p in candidates:
        dst=backup/p.relative_to(ROOT)
        if not dst.exists():dst.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(p,dst)
    confirmations={('sequence_03','yaw_flip','2'),('sequence_03','implied_speed','4'),('sequence_03','implied_speed','6'),('sequence_05','implied_speed','3'),('sequence_05','implied_speed','8')}
    for suffix in ['01','03','04','holdout']:
        p=OUT/f'flags_{suffix}.csv';data=rows(p)
        for r in data:
            if (r['seq'],r['rule'],r['track_id']) in confirmations:r['checked']='yes';r['correct']='yes'
        csv_write(p,data)
    results=rows(OUT/'human_review_results.csv')
    for r in results:
        if (r['seq'],r['rule'],r['track_id']) in confirmations:
            executor = "P1" if r["rule"] == "yaw_flip" else {"sequence_03": "P2", "sequence_05": "P3"}[r["seq"]]
            r.update(human_correct='yes',status=f'human_confirmed_{executor.lower()}_repaired',evidence=f'P5 reviewed and explicitly confirmed this error; {executor} applied the requested repair on CVAT. Saved annotation read-back verified, see correction_log.csv.')
        elif r['status']=='reviewed_outcome_not_individually_recorded':
            r.update(status='human_review_no_issue_or_inconclusive',evidence='P5 states the remaining reviewed sequences have no issue or insufficient evidence. This statement does not distinguish these outcomes per flag; correct remains blank and the specific uncertain scope stays Hold.')
    csv_write(OUT/'human_review_results.csv',results)
    log=rows(OUT/'human_review_log.csv')
    for r in log:
        if r['case_id'] in ['R04','R05','R09']:
            r['finding']='P5 truc tiep review va xac nhan loi; R04: P1 sua yaw2 theo track10; R05: P2 noi ID4/6 tu f12; R09: P3 noi ID3/8 tu f15. Doc lai CVAT da khop; khong phat sinh luot mo anh moi.'
    csv_write(OUT/'human_review_log.csv',log)
    corrections=[
        dict(seq='sequence_03',task_id=57,job_id=57,tracks='2; reference 10',frames='6-9',operation='align_yaw',reviewer='P5',confirmed_by='human_visual_review_and_explicit_instruction',executed_by='P1',method='human_reviewed_member_edit',before='yaw=0 rad at frames6-9',after='yaw=-pi rad, same as track10; 4 cuboids corrected',verification='exact saved read-back; other fields/tracks unchanged'),
        dict(seq='sequence_03',task_id=57,job_id=57,tracks='4;6',frames='12-19',operation='repair_id_switch',reviewer='P5',confirmed_by='human_visual_review_and_explicit_instruction',executed_by='P2',method='human_reviewed_member_edit',before='max implied speeds84.458270/84.443851 m/s',after='max implied speeds0.990481/1.135331 m/s; 16 cuboids reassociated',verification='exact saved read-back; ID continuity across frame11-12 restored'),
        dict(seq='sequence_05',task_id=59,job_id=59,tracks='3;8',frames='15-19',operation='repair_id_switch',reviewer='P5',confirmed_by='human_visual_review_and_explicit_instruction',executed_by='P3',method='human_reviewed_member_edit',before='max implied speeds94.592365/90.894692 m/s',after='max implied speeds0.963940/7.748122 m/s; 10 cuboids reassociated',verification='exact saved read-back; ID continuity across frame14-15 restored; frozen holdout detector output retained'),
    ]
    csv_write(OUT/'correction_log.csv',corrections)
    changes=rows(OUT/'review_changes.csv');changes=[r for r in changes if r['operation'] not in ['align_yaw','repair_id_switch','align_yaw_assisted','repair_id_switch_assisted']]
    for c in corrections:
        changes.append(dict(seq=c['seq'],track_id=c['tracks'],frames=c['frames'],operation=c['operation'],before=c['before'],after=c['after'],evidence=f"Human reviewer P5 confirmed; {c['executed_by']} executed per instruction; exact CVAT read-back verified."))
    for change in changes:
        change["qc_owner"] = "P4"
    csv_write(OUT/'review_changes.csv',changes)
    qc=rows(OUT/'qc6.csv')
    for r in qc:
        key=(r['seq'],r['cam'])
        if key==('sequence_03','cam01'):
            r.update(verdict='Release',flags_confirmed='3',flags_false='0',main_root_cause='LBL',condition='P5 xac nhan yaw2 va ID4/6 sai; P1 sua yaw f6-9 theo track10, P2 noi ID4/6 f12-19. Doc lai da khop; max speed sau sua <=1.136m/s. Release phan nhan3D da sua, tach rieng Hold cam05.')
        elif key==('sequence_05','cam05'):
            r.update(verdict='Release',flags_confirmed='2',flags_false='0',main_root_cause='LBL',condition='P5 xac nhan ID3/8 switch that; P3 noi lai tu f15-19. Doc lai da khop, max speed sau sua <=7.749m/s. Release nhan3D da sua; tach rieng Hold calib cam01, khong chay lai detector holdout.')
        elif r['verdict']=='Hold':
            r['condition']='P5 da review; cac muc con lai khong thay van de hoac chua du bang chung (chua tach ro tung co). Giu Hold pham vi nay thay vi tu gan correct=no; chi ket luan Release/Rework khi co nhan xet rieng. '+r['condition'].split('Chua co ket luan rieng')[0]
    csv_write(OUT/'qc6.csv',qc)
    s=json.loads((LOCAL/'final_review_summary.json').read_text(encoding='utf-8'))
    s.update(confirmed_correct_practice=4,practice_without_binary_outcome=4,confirmed_correct_holdout=2,holdout_without_binary_outcome=1,confirmed_correct_total=6,corrected_cuboids=30,qc_release=11,qc_hold=4,human_reviewer='P5',correction_executors=[c['executed_by'] for c in corrections],correction_method='human_reviewed_member_edit')
    save(LOCAL/'final_review_summary.json',json.dumps(s,ensure_ascii=False,indent=2)+'\n')
    total_by_seq={k:sum(r['verdict']==k for r in qc) for k in ['Release','Hold']};assert total_by_seq=={'Release':11,'Hold':4}

    # Current definitive review record; earlier stages are explicitly historical.
    p=OUT/'review_history.md';old=(backup/'ket-qua/review_history.md').read_text(encoding='utf-8')
    current='''# Kết quả review người và sửa theo chỉ định · Day27

Nguyễn Hải Đăng(P5) trực tiếp kiểm tra trên CVAT, xác nhận lỗi yaw/ID dưới đây và chỉ định sửa. P1 sửa yaw track 2 ở sequence 03. P2 nối lại ID track 4/6 ở sequence 03. P3 nối lại ID track 3/8 ở sequence 05. Bản lưu CVAT dùng để kiểm tra kết quả trước và sau sửa. Lịch sử11dòngAI ban đầu được giữ nguyên; không thêm lượt mở ảnh vì lần sửa này chỉ xử lý tọa độ/metadata.

## Các lỗi được người xác nhận và đã sửa

| Sequence | Track | Phạm vi sửa | Kết quả sau lưu |
|---|---|---|---|
|03|2, tham chiếu10|Yaw frame6–9 từ0 về−π; các frame khác đã khớp|Yaw track2 trùng track10 trên20frame;4cuboid đổi yaw|
|03|4 và6|Nối lại ID từframe12 đến19, giữ ID gốc/thuộc tính track|Tốc độ lớn nhất từ84,458/84,444 xuống0,990/1,135m/s;16cuboid được gắn lại đúng ID|
|05|3 và8|Nối lại ID từframe15 đến19|Tốc độ lớn nhất từ94,592/90,895 xuống0,964/7,748m/s;10cuboid được gắn lại đúng ID|

Giao dịch có bản sao trước sửa, kiểm tra trạng thái trước khi ghi và đọc lại sau khi lưu. Đã xác minh30cuboid thay đổi đúng phạm vi, các trường/track ngoài chỉ định giữ nguyên; cả5job vẫn Completed. Việc nối ID kéo dài tới cuối sequence vì sau thời điểm switch, hai ID tiếp tục bám nhầm xe; chỉ đổi một frame sẽ tạo switch mới.

Các sửa trước đó của P5 vẫn giữ: track5seq04 dài9,50m đã thu còn4,722–4,896m trên20frame nội suy; track90 đã bị xóa; track2seq05 frame0 được chỉnh nhỏ. Không suy thêm kết luận nguyên nhân ghost từ thao tác xóa.

## Kết quả cờ và bàn giao hiện tại

- Thực hành: **4cờ đúng được người xác nhận/8đã xem**, 0cờ sai được xác nhận,4cờ chưa có kết luận nhị phân riêng (gồm track90 đã xóa). Precision trên phần có kết luận là4/4; chưa đủ kết luận precision toàn bộ8cờ, chưa đo recall.
- Holdout: **2cờ ID đúng được người xác nhận/3đã xem** và đã sửa; cờcalib cam01 còn chưa đủ kết luận. Giữ nguyên camera/track/frame/luật/giá trị của lần chạy detector gốc; chỉ cập nhật checked/correct, không chạy lại detector.
- QC6: **11Release có điều kiện,4Hold**. Đã bỏ Hold ởseq03cam01 vàseq05cam05 sau sửa có xác nhận.
-4Hold còn lại: seq01cam01(track3), seq01cam03(calib), seq03cam05(sync), seq05cam01(calib). P5 cho biết các mục còn lại không có vấn đề hoặc không đủ bằng chứng, chưa phân loại riêng; không tự đánh dấu tất cả là cờ sai. Hold giới hạn theo cảnh báo, không có nghĩa người chưa review.
-Quỹ vẫn **23/30bộ duy nhất**, theo sequence5,3,6,4,5; còn7lượt. Các thao tác sửa tọa độ không mở ảnh mới nên không cộng lượt.

Nguồn: [human_review_results.csv](human_review_results.csv), [correction_log.csv](correction_log.csv), [review_changes.csv](review_changes.csv). Snapshot trước/sau và receipt kỹ thuật ởlocal/human-review, không đưa lênGit. Các thông số yaw/vận tốc trên được tính trực tiếp từ annotation đã lưu, không phải chạy lại bộ detector holdout.
'''
    save(p,current+'\n<details>\n<summary>Lịch sử trước xác nhận bổ sung (đã được cập nhật bên trên)</summary>\n\n'+old+'\n</details>\n')

    p=OUT/'decision.md';text=p.read_text(encoding='utf-8');lines=[]
    for line in text.splitlines():
        if line.startswith('| sequence_03 | Track `2`'):
            line='| sequence_03 | Track `2`, frame6–9 | Release sau sửa | P5 xác nhận yaw sai; đã chỉnh yaw theo track10 về−π;4cuboid đổi yaw, toàn track khớp tham chiếu | Người kiểm:P5; thực thi:P1 theo chỉ định; bản CVAT đã lưu và đọc lại khớp |'
        elif line.startswith('| sequence_03 | Track `4`'):
            line='| sequence_03 | Track `4` và`6`, nối lại từframe12–19 | Release sau sửa | P5 xác nhận ID switch thật ở11→12; sau sửa maxspeed0,990/1,135m/s thay84,458/84,444m/s | Các ID và thuộc tính giữ nguyên; gắn lại tọa độ đúng đối tượng từframe12 đến cuối; đọc lại CVAT khớp |'
        elif line.startswith('| sequence_05 | Track `3`'):
            line='| sequence_05 | Track `3` và`8`, nối lại từframe15–19 | Release sau sửa | P5 xác nhận ID switch thật; maxspeed sau sửa0,964/7,748m/s thay94,592/90,895m/s | Người kiểm:P5; thực thi: P3 theo chỉ định; không chạy lại detector holdout hoặc sửa giá trị cờ gốc |'
        elif line.startswith('| sequence_03 | `cam01`'):
            line=line.replace('Độc lập với sửa nhãn 3D (track `2`, `4`, `6`) và sửa đồng bộ `cam05`','Nhãn3D track2/4/6 đã sửa; phần nghi đồng bộcam05 vẫn Hold riêng')
        elif 'P5 đã review; chưa có kết luận riêng cho cờ này.' in line:
            line=line.replace('P5 đã review; chưa có kết luận riêng cho cờ này.','P5 đã review, cho biết các mục còn lại không có vấn đề hoặc chưa đủ bằng chứng; chưa phân loại riêng cờ này.')
        lines.append(line)
    save(p,'\n'.join(lines)+'\n')
    # Replace active summary, while keeping numeric distributions and teammate content.
    p=OUT/'check_report.md';text=p.read_text(encoding='utf-8')
    a=text.index('| Luật | Sequence có cờ');b=text.index('## Phân biệt calibration',a)
    table='''|Luật|Cờ báo/đã xem|Đúng xác nhận|Sai xác nhận|Chưa kết luận nhị phân|
|---|---:|---:|---:|---:|
|calib_step|1/1|0|0|1|
|moving_only|1/1|0|0|1|
|size_plausible|1/1|1|0|0|
|size_drift + yaw_flip|2/2|1|0|1|
|implied_speed|2/2|2|0|0|
|no_support|1/1|0|0|1 (track đã xóa)|
|**Tổng**|**8/8**|**4**|**0**|**4**|

Người kiểmP5 xác nhận yaw track2 và ID4/6seq03; P1 sửa yaw, P2 nối ID. Bản lưu đã được đọc lại trên CVAT. **4đúng xác nhận/8đã xem** chưa phải precision đầy đủ khi còn4cờ chưa có kết luận nhị phân riêng. Trên phần có kết luận:4/4; chưa đo recall. Cờ chưa kết luận không được tính là sai. Xem [correction_log.csv](correction_log.csv).

'''
    text=text[:a]+table+text[b:]
    start=text.index('## Holdout sau review')
    text=text[:start]+'''## Holdout sau review và sửa theo chỉ định

P5 xác nhận ID switch thật của track3/8 ởframe14→15. P3 đã nối lại ID từ frame 15–19; sau lưu, maxspeed lần lượt0,964 và7,748m/s. Hai cờ implied_speed cập nhật correct=yes, checked=yes. Cờcalib cam01 vẫn Hold vì nhận xét còn lại là không thấy vấn đề hoặc chưa đủ bằng chứng, chưa tách riêng từng cờ. Chỉnh nhỏ track2frame0 trước đó được giữ nguyên.

Tỷ lệ2đúng xác nhận/3đã xem; precision phần có kết luận2/2. Không chạy lại detector và không đổi camera/track/frame/luật/giá trị holdout gốc. Reviewer là P5, người trực tiếp kiểm tra; P3 trực tiếp nối lại ID, ghi riêng trong correction_log.csv. Quỹ không tăng, vẫn23/30.
'''
    save(p,text)
    marker='## Cập nhật theo xác nhận lỗi và sửa có hỗ trợ'
    note='''## Cập nhật theo xác nhận lỗi và sửa có hỗ trợ

P5 trực tiếp xác nhận yaw track2seq03 cần khớp track10, ID4/6seq03 switch ở11→12 và ID3/8seq05 switch thật. P1 sửa 4 cuboid yaw, P2 sửa 16 cuboid ID ở seq03, P3 sửa 10 cuboid ID ở seq05; đọc lại khớp, các track khác giữ nguyên. **Reviewer=P5; người thực thi sửa bổ sung=P1, P2, P3**.

Hồ sơ hiện tại:4cờ đúng xác nhận/8cờ thực hành đã xem;2cờ ID đúng/3cờ holdout đã xem. Còn4cờ thực hành và1cờ holdout chưa có kết luận nhị phân riêng. Kết luận mới thay thế bản tổng hợp trước. QC6 hiện11Release có điều kiện,4Hold (seq01cam01,seq01cam03,seq03cam05,seq05cam01); người kiểm nói các mục khác không có vấn đề hoặc chưa đủ bằng chứng, chưa tách riêng nên không tự gán cờ sai. Quỹ23/30 giữ nguyên.

Chi tiết: [review_history.md](../../ket-qua/review_history.md) và [correction_log.csv](../../ket-qua/correction_log.csv).
'''
    # Remove superseded summary paragraphs, rather than appending contradictory final claims.
    for p in (ROOT/'report/team').glob('*.md'):
        if p.name=='MSSV_HoTen.md':continue
        text=p.read_text(encoding='utf-8').split('\n'+marker)[0]
        text=re.sub(r'### Cập nhật sau review người\n.*?(?=## 4\. Exit ticket)', '',text,flags=re.S)
        text=text.replace('**1 đúng xác nhận bằng sửa kích thước /8đã xem**','**4 đúng xác nhận/8 đã xem**')
        text=text.replace('7 chưa có kết luận nhị phân riêng','4 chưa có kết luận nhị phân riêng')
        text=text.replace('QC6 có9Release,6Hold','QC6 có11Release,4Hold').replace('QC6 có 9Release,6Hold','QC6 có 11Release,4Hold')
        text=text.replace('chưa có kết luận nhị phân riêng cho hai cờID','hai cờID đã được P5 xác nhận và thành viên phụ trách sửa theo nhật ký')
        text=text.replace('chưa có kết luận nhị phân riêng cho hai cờ ID','hai cờ ID đã được P5 xác nhận và thành viên phụ trách sửa theo nhật ký')
        if p.name=='group_report.md':
            a=text.index('- **Hold có điều kiện:**');b=text.index('## 5.',a)
            text=text[:a]+'''- **Release sau sửa được xác nhận:** seq03 track2 đã đồng bộ yaw theo10, track4/6 được nối lại từframe12; seq05 track3/8 được nối lại từframe15. Reviewer P5. P1 sửa yaw track 2 ở sequence 03. P2 nối lại ID track 4/6 ở sequence 03. P3 nối lại ID track 3/8 ở sequence 05.; không chỉnh ngưỡng hoặc chạy lại holdout.
- **Hold có điều kiện:** chỉ cònseq01cam01(track3),seq01cam03(calib),seq03cam05(sync),seq05cam01(calib). P5 đã kiểm tra, nhận xét chung không có vấn đề hoặc chưa đủ bằng chứng; chưa tách riêng từng cờ nên không tự đánh dấu sai.
- **QC6 cuối:**11Release có điều kiện,4Hold. Phần nhãn kích thước seq04 đã sửa và track90 đã xóa vẫn giữ nguyên.

'''+text[b:]
        text+='\n'+note
        save(p,text)
    for p in [ROOT/'TEAM.md',ROOT/'CP.md',OUT/'human_review.md',OUT/'cvat_features.md']:
        text=p.read_text(encoding='utf-8')
        addition='\n## Sửa bổ sung theo kết luận người\n\nP5 xác nhận yaw/IDseq03 và IDseq05; P1 sửa yaw track 2 ở sequence 03. P2 nối lại ID track 4/6 ở sequence 03. P3 nối lại ID track 3/8 ở sequence 05. 30cuboid thay đổi đúng phạm vi, không thêm lượt mở ảnh. Hiện4đúng/8cờ thực hành đã xem,2đúng/3cờ holdout đã xem; QC6=11Release,4Hold. Chi tiết trong ket-qua/review_history.md và correction_log.csv.\n'
        text=text.split('\n## Sửa bổ sung theo kết luận người')[0]+addition
        save(p,text)
    save(OUT/'final_validation.md','''# Kiểm tra hồ sơ sau sửa theo chỉ định người · Day27

- Người kiểm/nguồn kết luận: Nguyễn Hải Đăng(P5); P1 sửa yaw track 2 ở sequence 03. P2 nối lại ID track 4/6 ở sequence 03. P3 nối lại ID track 3/8 ở sequence 05.
-30cuboid đổi đúng phạm vi: yaw2seq03 f6–9 (4), ID4/6seq03 f12–19 (16), ID3/8seq05 f15–19 (10). Đọc lại CVAT khớp, các track/thuộc tính khác giữ nguyên;5job Completed.
- Maxspeed sau sửa:seq03 track4/6=0,990/1,135m/s;seq05 track3/8=0,964/7,748m/s. Đây là tính trực tiếp từ nhãn đã lưu, không chạy lại detector holdout.
- Ngưỡng và mã detector giữ nguyên commit khóae0df103; camera/track/frame/luật/giá trị cờ gốc giữ nguyên. Chỉ updated checked/correct theo xác nhận người.
- Quỹ23/30bộ, phân bổ5,3,6,4,5; sửa tọa độ không thêm lượt mở ảnh.
- Cờ thực hành:4đúng xác nhận/8đã xem,4chưa kết luận nhị phân; holdout:2đúng xác nhận/3đã xem,1chưa kết luận. Không tự gán cờ còn lại là sai.
- QC6:11Release có điều kiện,4Hold; các Hold có phạm vi/điều kiện cụ thể, không ghi người chưa review.
- Đã đồng bộ nhật ký, báo cáo, slide. Snapshot/receipt thô chỉ lưu local; không đưa ảnh hoặc annotation vào Git.
- Bản hoàn thiện vẫn chưa commit/push; trình bày và từng người tự nộpLMS cần xác nhận theo thực tế.

Kiểm lại bằng `python -B -m labkit --checkpoint submit` và `git diff --check`. Slide tạo bằng `python scripts/build_presentation.py`. Bằng chứng: [correction_log.csv](correction_log.csv), [review_history.md](review_history.md).
''')
    clean_current_summaries()
    print(json.dumps({'changed_cuboids':changed,'reviewer':'P5','executed_by':[c['executed_by'] for c in corrections],'practice_confirmed':4,'holdout_confirmed':2,'qc_release':11,'qc_hold':4,'image_budget':23}))

def clean_current_summaries():
    p=ROOT/'report/team/group_report.md';text=p.read_text(encoding='utf-8')
    text=re.sub(r'^- Bảng đúng/sai bộ kiểm tra.*$', '- Kết quả thực hành: **4 cờ đúng được P5 xác nhận/8 đã xem**, 0 cờ sai xác nhận, 4 cờ chưa có kết luận nhị phân riêng. Các lỗi đúng gồm yaw track2, ID track4/6 của sequence03 và kích thước track5 sequence04. Precision phần đã kết luận 4/4, chưa phải precision đầy đủ hoặc recall. Xem [check_report.md](../../ket-qua/check_report.md) và [correction_log.csv](../../ket-qua/correction_log.csv).',text,flags=re.M)
    text=re.sub(r'P5 đã review sequence 05;.*$', 'P5 đã review sequence05 và xác nhận ID3/8 switch thật; P3 đã sửa từ frame 15–19. Hai cờID cập nhật correct=yes; chỉ cờcalib cam01 còn để trống correct. Track2frame0 giữ chỉnh nhỏ trước đó.',text,flags=re.M)
    save(p,text)
    p=ROOT/'CP.md';text=p.read_text(encoding='utf-8')
    text=re.sub(r'^- \[x\] Tổng hợp kết quả người:.*$', '- [x] Tổng hợp kết quả người: **4 đúng xác nhận/8 đã xem** ở thực hành, 0 sai xác nhận, 4 chưa kết luận nhị phân; holdout có2đúng/3đã xem. Không dùng lại kết luận AI8/8 hoặc tự gán cờ còn lại là sai.',text,flags=re.M)
    text=re.sub(r'^- \[x\] P5 review cả.*$', '- [x] P5 review cả8cờ thực hành; đã xác nhận yaw2, ID4/6seq03 và kích thước track5seq04. Các sửa đã lưu, track90 đã xóa; các mục chưa phân loại riêng giữ Hold.',text,flags=re.M)
    save(p,text)
    p=ROOT/'report/team/2A202603166_DangQuocThai.md';text=p.read_text(encoding='utf-8')
    text=re.sub(r'^- Một cờ được đối chiếu khi rà nhật ký:.*$', '- Một cờ được đối chiếu khi rà nhật ký: ID4/6sequence03 frame11–12. P5 trực tiếp xác nhận ID switch thật; P2 nối lại từ frame 12–19 theo chỉ định và đọc lại CVAT khớp. Reviewer=P5, nguồn thao tác sửa hỗ trợ ghi riêng; tổng quỹ vẫn23/30.',text,flags=re.M)
    save(p,text)
    p=ROOT/'report/team/2A202603171_DangMinhQuan.md';text=p.read_text(encoding='utf-8')
    text=text.replace('vẫn để trống correct cho3cờ chưa có kết luận riêng', 'điền correct=yes cho2cờID đã được người xác nhận; chỉ để trống correct cho cờcalib')
    text=text.replace('vẫn để trống correct cho 3 cờ chưa có kết luận riêng', 'điền correct=yes cho2cờID đã được người xác nhận; chỉ để trống correct cho cờcalib')
    save(p,text)
    p=OUT/'cvat_features.md';text=p.read_text(encoding='utf-8')
    text=re.sub(r'^P5 đã review.*Chỉ size_plausible.*$', 'P5 đã review23bộ và hoàn tất5job. Kết luận bổ sung xác nhận4cờ thực hành đúng (kích thước, yaw và2ID),2cờID holdout đúng; đã sửa trênCVAT. Track90 bị xóa ghi riêng. Không dùng kết quảAI8/8 làm precision người; trên8cờ thực hành còn4cờ chưa có kết luận nhị phân riêng.',text,flags=re.M)
    text=re.sub(r'P5 đã review23bộ và hoàn tất5job\. Chỉ size_plausible.*', 'P5 đã review23bộ và hoàn tất5job. Kết luận bổ sung xác nhận4cờ thực hành đúng (kích thước, yaw và2ID),2cờID holdout đúng; đã sửa trênCVAT. Track90 bị xóa ghi riêng. Không dùng kết quả AI8/8 làm precision người; trên8cờ thực hành còn4cờ chưa có kết luận nhị phân riêng.',text)
    text=re.sub(r'P5 đã review 23 bộ và hoàn tất 5job\. Chỉ size_plausible.*', 'P5 đã review23bộ và hoàn tất5job. Kết luận bổ sung xác nhận4cờ thực hành đúng (kích thước, yaw và2ID),2cờID holdout đúng; đã sửa trênCVAT. Track90 bị xóa ghi riêng. Không dùng kết quả AI8/8 làm precision người; trên8cờ thực hành còn4cờ chưa có kết luận nhị phân riêng.',text)
    save(p,text)
    # Spacing in authored prose only; protect links, code spans and fenced commands.
    paths=[ROOT/'TEAM.md',ROOT/'CP.md',OUT/'check_report.md',OUT/'decision.md',OUT/'review_history.md',OUT/'cvat_features.md',OUT/'human_review.md',OUT/'final_validation.md']+list((ROOT/'report/team').glob('*.md'))
    def prose(value):
        value=re.sub(r'\b(track|frame|job|seq|sequence|CVAT|slide)(?=\d)',r'\1 ',value,flags=re.I)
        value=re.sub(r'(?<=\d)(?=(?:frame|track|lượt|cờ|bộ|keyframe|đã|đúng|sai|chưa|lỗi|m/s|px|m\b|Release|Hold|Rework|cuboid|cặp|dòng|sự kiện))',' ',value)
        value=re.sub(r'\b(cả|ghi|có|thêm|tổng|lại|đúng|đã|sau|trên|về|từ|đến|chưa|phải|đủ|dài|cho|lượt|slide|cờ|còn)(?=\d)',r'\1 ',value)
        return value.replace('ReviewerP5','Reviewer P5').replace('thực thiP1','thực thi P1').replace('trênCVAT','trên CVAT').replace('theo10','theo track10')
    for p in paths:
        if p.name=='MSSV_HoTen.md':continue
        data=p.read_text(encoding='utf-8');out=[];fenced=False
        for line in data.splitlines():
            if line.lstrip().startswith('```'):fenced=not fenced;out.append(line);continue
            if fenced:out.append(line);continue
            parts=re.split(r'(`[^`]+`|\]\([^)]+\))',line)
            out.append(''.join(part if n%2 else prose(part) for n,part in enumerate(parts)))
        save(p,'\n'.join(out)+'\n')

if __name__=='__main__':main()
