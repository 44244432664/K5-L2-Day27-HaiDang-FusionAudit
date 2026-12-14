"""Build the six-page, image-free Day27 presentation from reviewed results."""
from pathlib import Path
import csv
import re
import textwrap

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
from matplotlib.patches import FancyBboxPatch
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT/'ket-qua'
NAVY='#19384e'; TEAL='#147c7a'; INK='#203c50'; MUTED='#577185'
plt.rcParams.update({'font.family':'DejaVu Sans','pdf.fonttype':42,'font.size':12})

def csv_rows(name):
    with (OUT/name).open(encoding='utf-8-sig',newline='') as f:
        return list(csv.DictReader(f))

def base(number, title, subtitle):
    fig=plt.figure(figsize=(16,9), facecolor='#f3f6f9')
    fig.patches.append(FancyBboxPatch((0,0.855),1,0.145,boxstyle='square,pad=0',transform=fig.transFigure,facecolor=NAVY,edgecolor='none',zorder=-1))
    fig.text(.035,.94,title,color='white',fontsize=24,weight='bold',va='center')
    fig.text(.035,.885,subtitle,color='#d1e2ed',fontsize=11,va='center')
    fig.text(.035,.025,'HaiDang · Day27 · Nhánh A · lock-d27: e0df103 · Review người: P5 / CVAT Luma',fontsize=9,color=MUTED)
    fig.text(.965,.025,f'{number}/6',ha='right',fontsize=10,color=MUTED)
    return fig

def box(fig, rect, title=None):
    ax=fig.add_axes(rect);ax.set_xlim(0,1);ax.set_ylim(0,1);ax.axis('off')
    ax.add_patch(FancyBboxPatch((.005,.005),.99,.99,boxstyle='round,pad=0.004,rounding_size=.02',facecolor='white',edgecolor='#d3e0e8',linewidth=1))
    if title:ax.text(.035,.935,title,va='top',fontsize=15,weight='bold',color=NAVY)
    return ax

def readable(text):
    text=re.sub(r'\b(track|frame|job)(?=\d)',r'\1 ',text,flags=re.I)
    text=re.sub(r'(?<=\d)(?=(?:frame|track|lượt|cờ|bộ|keyframe|đã|đúng|sai|chưa|lỗi|m/s|px|m\b|Release|Hold|Rework))',' ',text)
    return text

def paras(ax, texts, y=.82, width=72, fontsize=13, line=.07):
    if ax.get_position().height < .3:
        y=min(y,.68)
    for text in texts:
        wrapped=textwrap.wrap(readable(text),width=width,break_long_words=False,break_on_hyphens=False)
        ax.text(.04,y,'\n'.join(wrapped),va='top',fontsize=fontsize,color=INK,linespacing=1.45)
        y-=line*len(wrapped)+.065

def table(ax, data, columns, widths, top=.84, bottom=.07, fontsize=11):
    t=ax.table(cellText=[[readable(str(v)) for v in row] for row in data],colLabels=columns,cellLoc='left',colLoc='left',colWidths=widths,bbox=[.035,bottom,.93,top-bottom])
    t.set_zorder(5)
    t.auto_set_font_size(False);t.set_fontsize(fontsize)
    for (r,c),cell in t.get_celld().items():
        cell.set_edgecolor('#d8e4ec');cell.set_linewidth(.6);cell.PAD=.07
        if r==0:cell.set_facecolor(NAVY);cell.set_text_props(color='white',weight='bold')
        else:cell.set_facecolor('#eef4f8' if r%2==0 else 'white');cell.set_text_props(color=INK)
    return t

def main():
    health=[r for n in range(1,5) for r in csv_rows(f'track_health_{n:02}.csv')]
    flags=[r for n in range(1,5) for r in csv_rows(f'flags_{n:02}.csv')]
    holdout=csv_rows('flags_holdout.csv'); qc=csv_rows('qc6.csv')
    with PdfPages(OUT/'present.pdf') as pdf:
        # 1. Preserve the locked threshold story.
        fig=base(1,'1. Ngưỡng khóa từ 41 track thực hành','Nguồn: track_health_01..04.csv, thresholds.yaml · Giữ nguyên ngưỡng và mã detector sau tag')
        ax=box(fig,[.035,.105,.54,.705],'Ngưỡng và căn cứ từ phân bố')
        data=[['calib_deg','0,5°','Tiêu chí lô cố định; ≈8,73px'],['calib_min_frames','3','Giữ chuỗi lệch 12frame'],['moving_px','6,0px','P95 chênh lệch:4,47px'],['moving_speed_ms','1,0m/s','Tách25track đỗ /16track chạy'],['size_cv','0,05','40/41track ≤0,021; đuôi0,111'],['yaw_jump_deg','120°','40track:0°; một track:180°'],['v_max_car_ms','50m/s','765/767bước ≤14,07m/s'],['no_support_frames','3','Chuỗi thiếu điểm kéo dài8frame'],['min_points','10','Lọc thiếu điểm thoáng qua']]
        table(ax,data,['Tham số','Giá trị','Căn cứ'],[.28,.17,.55],fontsize=11)
        ax=fig.add_axes([.63,.49,.325,.28]);ax.hist([float(r['speed_ms']) for r in health],bins=[0,1,3,6,9,12,15],color=TEAL,edgecolor='white');ax.axvline(1,color='#bd5535',ls='--');ax.set_title('Tốc độ trung vị · 41 track',fontsize=14,color=NAVY);ax.set_xlabel('m/s');ax.set_ylabel('Số track');ax.spines[['top','right']].set_visible(False)
        ax=fig.add_axes([.63,.145,.325,.23]);values=[float(r['size_cv']) for r in health];ax.scatter(range(41),values,color=TEAL,s=27);ax.axhline(.05,color='#bd5535',ls='--');ax.set_title('size_cv · một đuôi 0,1111',fontsize=14,color=NAVY);ax.set_xlabel('Chỉ số track');ax.spines[['top','right']].set_visible(False)
        pdf.savefig(fig);plt.close(fig)
        # 2. Human observations and unresolved flags are kept distinct.
        fig=base(2,'2. Kết quả người kiểm và sửa nhãn thực tế','Nguồn: human_review_results.csv, review_changes.csv, review_history.md · P5 đã review cả 5 job')
        for x,val,label,color in [(.035,'8','Cờ thực hành đã xem',NAVY),(.275,str(sum(r['correct']=='yes' for r in flags)),'Cờ đúng người xác nhận',TEAL),(.515,str(sum(not r['correct'] for r in flags)),'Chưa kết luận nhị phân','#af7522'),(.755,'23/30','Quỹ lượt đã xác nhận',NAVY)]:
            ax=box(fig,[x,.65,.21,.16]);ax.text(.07,.62,val,fontsize=32,weight='bold',color=color);ax.text(.07,.2,label,fontsize=11,color=INK)
        ax=box(fig,[.035,.115,.53,.48],'Đối chiếu theo luật (đã xem / đúng / chưa kết luận)')
        rules=[('calib_step','calib_step'),('moving_only','moving_only'),('size_plausible','size_plausible'),('size_drift + yaw','size'),('implied_speed','implied_speed'),('no_support','no_support')]
        data=[]
        for label,key in rules:
            selected=[r for r in flags if r['rule'] in ['size_drift','yaw_flip']] if key=='size' else [r for r in flags if r['rule']==key]
            data.append([label,str(len(selected)),str(sum(r['correct']=='yes' for r in selected)),str(sum(not r['correct'] for r in selected))])
        table(ax,data,['Luật','Đã xem','Đúng','Chưa KL'],[.47,.18,.15,.2],fontsize=12)
        ax=box(fig,[.595,.115,.37,.48],'Người xác nhận, sửa theo chỉ định')
        paras(ax,['P5 đã sửa kích thước track5seq04:9,50m →4,722–4,896m. Track90 đã xóa, ghi riêng.','P5 xác nhận yaw2seq03 sai và ID4/6 switch thật. Assistant đã sửa theo chỉ định: yaw f6–9, nối ID từf12.','4 đúng /8đã xem; còn4cờ chưa có kết luận nhị phân. Precision phần có kết luận4/4; chưa có cờ sai xác nhận, chưa đo recall.'],width=48,fontsize=12,line=.055)
        pdf.savefig(fig);plt.close(fig)
        # 3. Show numerical signatures without overstating human adjudication.
        fig=base(3,'3. Calibration hay đồng bộ: chữ ký từ số đo','Nguồn: check_report.md · Các số px là thống kê script; kết luận camera riêng vẫn Hold')
        ax=fig.add_axes([.075,.27,.51,.48]);x=np.arange(3);a=[18.71,1.93,13.46];b=[20.53,12.48,11.35]
        ax.bar(x-.17,a,.34,label='Xe đỗ',color=NAVY);ax.bar(x+.17,b,.34,label='Xe chạy',color='#cb8a35');ax.axhline(8.73,color='#b4483c',ls='--',label='0,5° ≈8,73px');ax.set_xticks(x,['Seq01 cam03\nf8–19','Seq03 cam05\nf0–9','Seq05 cam01\nf12']);ax.set_ylabel('Độ lệch trung vị (px)');ax.legend(fontsize=10);ax.spines[['top','right']].set_visible(False)
        for i,(v,w) in enumerate(zip(a,b)):
            ax.text(i-.17,v+.4,f'{v:.2f}',ha='center',fontsize=11);ax.text(i+.17,w+.4,f'{w:.2f}',ha='center',fontsize=11)
        ax=box(fig,[.64,.18,.325,.62],'Cách đọc và giới hạn')
        paras(ax,['Cả xe đỗ và xe chạy cùng lệch từ một frame: gợi ý calibration (SNS).','Xe đỗ gần khớp, xe chạy lệch: gợi ý đồng bộ (SNS/PRC).','P5 đã review nhưng chưa ghi kết luận riêng cho từng cờ camera. Completed và không sửa cuboid chưa đủ xác nhận/loại bỏ lỗi cảm biến.'],width=42,fontsize=13,line=.06)
        pdf.savefig(fig);plt.close(fig)
        # 4. Frozen holdout values survive human review.
        fig=base(4,'4. Holdout: giữ kết quả một lần chạy sau khóa','Nguồn: flags_holdout.csv, review_changes.csv · Chỉ cập nhật checked; không chạy lại detector')
        ax=box(fig,[.035,.38,.93,.42],'Ba cờ gốc: hai lỗi ID đã được người xác nhận và sửa')
        data=[[r['rule'],r['cam'] or 'track '+r['track_id'],r['frame_from']+'–'+r['frame_to'],r['value'],'Xác nhận / đã sửa' if r['correct']=='yes' else 'Đã xem / chưa KL'] for r in holdout]
        table(ax,data,['Luật','Đơn vị','Frame','Giá trị gốc','Review người'],[.23,.17,.12,.19,.29],fontsize=13)
        ax=box(fig,[.035,.115,.445,.21],'Lịch sử thực tế ở sequence05')
        paras(ax,['P5 xác nhận ID3/8 switch thật. Assistant nối lại từf15–19; maxspeed sau sửa0,964/7,748m/s. Track2frame0 giữ chỉnh nhỏ trước đó.'],width=64,fontsize=12,line=.085)
        ax=box(fig,[.51,.115,.455,.21],'Quyết định có điều kiện')
        paras(ax,['Release nhãn3D track3/8 sau sửa; cam01 f12–19 còn Hold. Giữ toàn bộ giá trị cờ gốc; không chạy lại detector holdout.'],width=64,fontsize=12,line=.085)
        pdf.savefig(fig);plt.close(fig)
        # 5. Smallest supported scope, not a blanket release.
        release_count=sum(r['verdict']=='Release' for r in qc);hold_count=sum(r['verdict']=='Hold' for r in qc)
        fig=base(5,f'5. Bàn giao: {release_count} Release có điều kiện, {hold_count} Hold','Nguồn: qc6.csv, decision.md, correction_log.csv · Người kiểm P5; sửa bổ sung bằng assistant theo chỉ định')
        ax=box(fig,[.035,.12,.49,.68],'QC6 · 5 sequence × 3 camera')
        for col,cam in enumerate(['cam01','cam03','cam05']):
            ax.text(.26+col*.27,.81,cam,ha='center',weight='bold',color=NAVY)
        for row in range(5):
            ax.text(.035,.69-row*.125,f'Seq{row+1:02}',va='center',color=NAVY)
            for col,cam in enumerate(['cam01','cam03','cam05']):
                r=next(r for r in qc if r['seq']==f'sequence_{row+1:02}' and r['cam']==cam)
                x=.145+col*.27;y=.64-row*.125;release=r['verdict']=='Release'
                ax.add_patch(FancyBboxPatch((x,y),.235,.105,boxstyle='round,pad=.005',facecolor='#e3f2ec' if release else '#fff1d8',edgecolor=TEAL if release else '#b78030'))
                ax.text(x+.117,y+.054,r['verdict'],ha='center',va='center',fontsize=12,color=TEAL if release else '#946224',weight='bold')
        ax=box(fig,[.555,.12,.41,.68],'Phạm vi và điều kiện')
        paras(ax,['Release sau sửa: seq04track5/90; yaw2 vàID4/6seq03; ID3/8seq05. Các track ngoài chỉ định giữ nguyên.','4Hold còn lại: seq01cam01(track3), seq01cam03(calib), seq03cam05(sync), seq05cam01(calib). Người kiểm chưa phân loại riêng không lỗi/chưa đủ bằng chứng.','P5 trực tiếp kiểm và xác nhận; assistant thực thi sửa bổ sung.30cuboid thay đổi được đọc lại chính xác;5job vẫn Completed.','Quỹ23/30 giữ nguyên vì sửa tọa độ không mở ảnh mới. Không tuyên bố recall100%.'],width=54,fontsize=12,line=.052)
        pdf.savefig(fig);plt.close(fig)
        # 6. Optional workshop: measurable limits are part of the pitch.
        fig=base(6,'6. Demo điểm cộng: CVAT Audit Copilot','Nguồn: cvat_features.md, tinh-nang/copilot_summary.csv · Chạy trên seq01–04; demo tối đa 2 phút')
        ax=box(fig,[.035,.43,.93,.37],'Từ số đo đến hàng đợi người kiểm')
        for x,title,body in [(.04,'Đèn camera','22/240 ô nghi ngờ\nKhông phải22lỗi xác nhận'),(.37,'Chẩn đoán số liệu','Gợi ý−0,90° /+210ms\nChưa nghiệm thu cảm biến'),(.7,'Hàng đợi + phiếu','Cũ11 → công cụ11lượt\nChưa chứng minh tiết kiệm')]:
            ax.text(x,.68,title,fontsize=17,color=TEAL,weight='bold');ax.text(x,.4,body,fontsize=13,color=INK,linespacing=1.8)
        ax=box(fig,[.035,.115,.445,.25],'Demo 0–100 giây')
        paras(ax,['Nêu box9,50m; mở audit_workbench.html, chỉ lưới/cặp frame; đối chiếu sửa thực tế4,722–4,896m và lịch sử P5.'],width=64,fontsize=13,line=.08)
        ax=box(fig,[.51,.115,.455,.25],'Giới hạn 100–120 giây')
        paras(ax,['3 thẻ tính năng, một công cụ chạy được. Chưa đo thời gian tiết kiệm, precision đầy đủ hoặc recall. Không chạy công cụ lên holdout.'],width=64,fontsize=13,line=.08)
        pdf.savefig(fig);plt.close(fig)
    print(OUT/'present.pdf')

if __name__=='__main__':
    main()
