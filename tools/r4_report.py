"""Render the saved R4 autopsy as Czech prose, figures and a standalone HTML report.

Requires matplotlib. No replay capability.
Run after r4_autopsy.py: uv run --with matplotlib==3.11.2 python tools/r4_report.py
"""
from pathlib import Path
import hashlib
import html
import json
import os
import sys

os.environ.setdefault('MPLCONFIGDIR','/tmp/qminers-r4-mpl')
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools.r4_autopsy import asof
OUT=ROOT/'analysis/r4-baseline'
S=json.loads((OUT/'summary.json').read_text())
C=pd.read_csv(OUT/'curve.csv'); M=pd.read_csv(OUT/'minutes.csv'); J=pd.read_csv(OUT/'jumps.csv')
F=pd.read_csv(ROOT/'logs/autopsy/core/fills.csv.gz')
Z=np.load(ROOT/'logs/autopsy/core/trace-recovered.npz')
T=Z['t']/1e6
EQ=Z['cash']+Z['inv']*Z['mid']-Z['penalty']
BLUE='#175b9a'; GREEN='#1c7b54'; RED='#b33d36'; GREY='#66707d'; ORANGE='#ba6b16'
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':10,'axes.spines.top':False,
                     'axes.spines.right':False,'axes.grid':True,'grid.alpha':.16,
                     'svg.fonttype':'none','pdf.fonttype':42})
FIGURES=[]


def save(fig,name,caption):
    fig.tight_layout(pad=1.5)
    for ext in ['svg','pdf','png']:
        fig.savefig(OUT/f'{name}.{ext}',dpi=155,bbox_inches='tight',facecolor='white')
    plt.close(fig)
    FIGURES.append(dict(name=name,caption=caption))


fig,ax=plt.subplots(3,1,figsize=(11,8),sharex=True,gridspec_kw={'height_ratios':[2,1,1]})
ax[0].plot(C.t_s,C.baseline/1e6,c=GREY,lw=1.3,label='Celá baseline (včetně rideru)')
ax[0].plot(C.t_s,C.core/1e6,c=BLUE,lw=1.4,label='Jádro (RIDE=False)')
ax[0].set(ylabel='PnL [mil. tick × lot]',title='R4: jeden souvislý účet přes celý TRAIN');ax[0].legend(loc='upper left')
ax[1].plot(C.t_s,C.mid,c=GREY,lw=.9);ax[1].set(ylabel='Market mid [tick]')
ax[2].fill_between(C.t_s,(C.core-C.core.cummax())/1000,0,color=RED,alpha=.75)
ax[2].set(ylabel='Drawdown jádra [tis.]',xlabel='Čas od začátku souboru [s]')
save(fig,'overview','PnL pochází z přesných uložených sekundových křivek. Mid je poslední známá callback kotace. Drawdown na této křivce je 11 988; hustší mark-to-mid stopa odhaluje 12 517.')

fig,ax=plt.subplots(2,2,figsize=(11,8))
x=np.array([.005,.1,1,5,30]);labels=list(['5ms','100ms','1s','5s','30s'])
for row,color in zip(S['groups']['site'],[BLUE,GREEN,GREY]):
    label={'_side':'Pasivní větev (_side)','_take':'Forecast takes','_unwind':'Unwind'}[row['group']]
    ax[0,0].plot(x,[row['markout_'+h] for h in labels],marker='o',c=color,label=label)
for row,color in zip(S['groups']['cancel_pending'],[BLUE,RED]):
    ax[0,1].plot(x,[row['markout_'+h] for h in labels],marker='o',c=color,
                 label='Běžné filly' if row['group']=='False' else 'Během cancel latency')
for a in ax[0]:
    a.set_xscale('log');a.axhline(0,c=GREY,lw=.7);a.set_xticks(x,labels)
    a.set(xlabel='Horizont po fillu',ylabel='Markout [tick / lot]');a.legend(fontsize=9)
ax[0,0].set_title('Agresivní vstupy platí spread, pak mají kladný markout')
ax[0,1].set_title('Rušené kotace: malá část objemu, velká toxicita')
dt=np.diff(np.r_[S['provenance']['first_event_us'],F.t,S['provenance']['last_event_us']])/1e6
held=np.r_[0,F.inv_after]
values=[dt[(held<0)&(abs(held)<=100)].sum(),dt[held==0].sum(),dt[(held>0)&(abs(held)<=100)].sum()]
ax[1,0].bar(['Short','Flat','Long'],np.array(values)/60,color=[RED,GREY,GREEN])
ax[1,0].set(ylabel='Čas [min]',title='Expozice: téměř rovnováha long / short')
ax[1,1].bar(M.start_s/60,M.pnl/1000,width=.85,color=np.where(M.pnl>=0,BLUE,RED))
ax[1,1].set(xlabel='Minuta účtu',ylabel='PnL za minutu [tis.]',title='97 ze 100 minut v zisku')
save(fig,'execution','Markout = sign × (budoucí pozorovaný mid − fill price), vážený loty; nejde o realizované PnL. Horizonty za koncem stopy jsou vyloučeny. Panely používají dvě různé skupiny fillů; unwind má jen 523 lotů.')

fig,ax=plt.subplots(1,2,figsize=(11,4.4))
bands=S['callback_step_bands'][1:]
ax[0].bar([r['band'] for r in bands],[r['approximate_carry']/1000 for r in bands],color=BLUE)
ax[0].tick_params(axis='x',labelrotation=15)
ax[0].set(xlabel='Absolutní změna callback midu [tick]',ylabel='Přibližný carry [tis.]',title='Většina carry vzniká na menších pohybech')
ax[1].scatter(J.net_move,J.inventory_before,s=20+J.max_step*2,
              c=np.where(J.aligned,GREEN,RED),alpha=.7,edgecolors='white')
for target in [170.418,1394.151,2942.734,3387.615,5245.987]:
    r=J.iloc[(J.t_s-target).abs().argmin()]
    ax[1].annotate(f'{r.t_s:.1f}s',(r.net_move,r.inventory_before),xytext=(4,7),textcoords='offset points',fontsize=8)
ax[1].axhline(0,c=GREY,lw=.7);ax[1].axvline(0,c=GREY,lw=.7)
ax[1].set(xlabel='Čistý posun během shluku [tick]',ylabel='Pozice před prvním skokem [lot]',title='52 ze 64 shluků: pozice správným směrem')
save(fig,'jumps-carry','Vlevo je aproximace pozice před timestampem × změna callback midu, nikoli přesný účetní rozklad. Celkem 1 101 440 versus přesný carry 1 059 516,50; rozdíl vzniká zejména intra-sweep a same-timestamp pořadím. Vpravo zelená znamená souhlas směru pozice a čistého posunu.')

PAIRS=[(170.418,1740.487),(1394.151,2942.734),(3387.615,4714.364),(5245.987,2149.0)]
EVENTS=[]
for number,pair in enumerate(PAIRS,1):
    fig,ax=plt.subplots(3,2,figsize=(12,8),sharex='col')
    for col,target in enumerate(pair):
        r=J.iloc[(J.t_s-target).abs().argmin()]
        at=float(r.t_s);window=(T>=at-2)&(T<=at+5)
        xx=T[window]-at; prices=Z['mid'][window]
        ax[0,col].step(xx,prices-prices[0],where='post',c=GREY,lw=1)
        near=F.loc[(F.t>=1e6*(at-2))&(F.t<=1e6*(at+5))]
        for sign,color,marker,label in [(1,GREEN,'^','Buy fill'),(-1,RED,'v','Sell fill')]:
            q=near.loc[near.sign==sign]
            ax[0,col].scatter(q.t/1e6-at,q.price-prices[0],c=color,marker=marker,s=10,alpha=.8,label=label)
        ax[0,col].set(title=f'{at:.3f}s · posun {r.net_move:+.1f} · pozice {r.inventory_before:+.0f}',ylabel='Cena od t−2s [tick]')
        ax[0,col].legend(fontsize=8,loc='best')
        # Exact position is reconstructed from fills, not a downsampled trace.
        ft=np.r_[at-2,near.t.to_numpy()/1e6,at+5]
        fi=asof(F.t.to_numpy(),F.inv_after.to_numpy(),ft*1e6,initial=0)
        ax[1,col].step(ft-at,fi,where='post',c=BLUE,lw=1)
        ax[1,col].axhline(100,c=GREY,ls=':',lw=.7);ax[1,col].axhline(-100,c=GREY,ls=':',lw=.7)
        ax[1,col].set(ylabel='Skutečná pozice [lot]')
        ax[2,col].plot(xx,(EQ[window]-EQ[window][0])/1000,c=BLUE)
        ax[2,col].set(ylabel='Δ equity jádra [tis.]',xlabel='Čas od prvního velkého kroku [s]')
        for a in ax[:,col]:a.axvline(0,c=ORANGE,ls='--',lw=.9)
        EVENTS.append(dict(time_s=at,net_move=float(r.net_move),inventory_before=float(r.inventory_before),
                           inventory_after_100ms=float(asof(F.t.to_numpy(),F.inv_after.to_numpy(),(at+.1)*1e6,initial=0)),
                           equity_pm1s=float(r.equity_pm1s),nearby_volume=int(r.nearby_volume)))
    save(fig,f'events-{number}',f'Detail událostí {number}: market mid, skutečné filly, pozice a mark-to-mid equity. Každý panel začíná 2 s před událostí; oranžová čára je první callback krok ≥5 ticků. Δ equity v obrázku se měří od t−2s, tabulka používá ±1s.')

fig,ax=plt.subplots(1,2,figsize=(11,4.5))
ax[0].step(C.t_s,C.rider_delta/1000,where='post',c=GREEN)
ax[0].set(xlabel='Čas [s]',ylabel='Baseline − jádro [tis.]',title='Rider: +34 258, hlavně tři krátké situace')
for column,color,label in [('core',BLUE,'Jádro'),('baseline',GREEN,'S riderem')]:
    w=C.loc[(C.t_s>=1390)&(C.t_s<=1401)]
    ax[1].plot(w.t_s-1394.150502,(w[column]-w[column].iloc[0])/1000,c=color,marker='.',label=label)
ax[1].axvline(0,c=ORANGE,ls='--',lw=.9)
ax[1].set(xlabel='Čas od skoku 1394.151s [s]',ylabel='Δ PnL od prvního bodu [tis.]',title='Největší přínos rideru: otočí výsledek skoku');ax[1].legend()
save(fig,'rider','Srovnání přesných uložených sekundových PnL křivek. Okna 1365–1395, 2142–2172 a 4982–5012 s vysvětlují 34 186 z 34 258 přírůstku. Průběh fillů rideru není k dispozici; detail panelu má sekundové rozlišení.')

# Two parallel renderings keep the readable report and the published result aligned.
md=[];body=[]

def heading(title,level=2):
    anchor='section-'+str(sum(x.startswith('## ') for x in md))
    md.append('#'*level+' '+title+'\n')
    body.append(f'<h{level} id="{anchor}">{html.escape(title)}</h{level}>')


def p(text):
    md.append(text+'\n');body.append('<p>'+html.escape(text)+'</p>')


def table(headers,rows):
    md.append('| '+' | '.join(headers)+' |\n| '+' | '.join(['---']*len(headers))+' |\n'+
              '\n'.join('| '+' | '.join(map(str,row))+' |' for row in rows)+'\n')
    body.append('<div class="table"><table><thead><tr>'+''.join('<th>'+html.escape(h)+'</th>' for h in headers)+
                '</tr></thead><tbody>'+''.join('<tr>'+''.join('<td>'+html.escape(str(v))+'</td>' for v in row)+'</tr>' for row in rows)+
                '</tbody></table></div>')


def figure(name):
    item=next(f for f in FIGURES if f['name']==name)
    md.append(f'![{item["caption"]}]({name}.png)\n\n{item["caption"]}\n')
    svg=(OUT/(name+'.svg')).read_text()
    svg=svg[svg.index('<svg'):svg.index('</svg>')+6]
    body.append('<figure>'+svg+'<figcaption>'+html.escape(item['caption'])+'</figcaption></figure>')


def n(value,dec=0):return f'{value:,.{dec}f}'.replace(',',' ')

heading('Rozborka jádra strategie · Round 4',1)
p('Jádro vydělalo 1 061 985,72 na celém R4 TRAIN. Je to stejná strategies/baseline.py s jedinou změnou RIDE=False. Celá baseline s riderem vydělala 1 096 243,72. Tato analýza čte již uložené výsledky a filly; nespouští další replay ani refit. Všechny časové řezy popisují jeden pokračující účet, nikdy nové účty nebo datové splity.')
p('Hlavní nález: jádro umí financovat agresivní směrové vstupy pasivními filly a vydělává následným držením správné expozice. Zisk není soustředěný do jediného crash eventu. Nejjasnější slabinou jsou kotace, které se vyplní během rušení; druhou je plná pozice na opačné straně náhlého skoku.')
figure('overview')
heading('1. Co přesně běželo a čemu říkáme PnL')
table(['Veličina','Jádro','Celá baseline'],[
    ['PnL','1 061 985,72','1 096 243,72'],['Objem [lot]','872 506','873 136'],
    ['Vyplněné order ID','7 191','7 193'],['Fill segmenty v této analýze','14 523','Trace nedochována'],
    ['Finální pozice','+100','+100'],['Penalizace','695,28','695,28']])
p('Soubor má 2 398 520 událostí od 0,005934 do 5999,999361 s, tedy zhruba 100 minut. Jednotkou PnL je tick × lot; nepřevádíme ji na koruny nebo procentní výnos bez kapitálového základu. Fill v metrice simulátoru znamená distinct filled order ID, zatímco jeden takový order může mít mnoho protistran a fill segmentů.')
p('Koeficienty modelů zůstaly původní. Strategie si průběžně aktualizuje order book, historii, volatilitu a kauzální kalibraci prahu pro takes. To je běžná práce stavové strategie; není to nový fit vah na R4. Samotný online kalibrační poměr se v zachráněné stopě nedochoval, proto jeho časový průběh neodhadujeme.')
heading('2. Účetní rozklad: spread téměř na nule, carry přes milion')
table(['Část','PnL [tick × lot]'],[['Pasivní/exekuční spread capture',n(S['decomposition']['spread_capture'],2)],
    ['Inventory carry',n(S['decomposition']['inventory_carry'],2)],['Finální likvidační mark proti poslednímu midu','−100,00'],
    ['Inventory penalty','−695,28'],['Součet','1 061 985,72']])
p('U každého fillu používáme market-only midpoint těsně před matching sweepem. Capture = sign × quantity × (mid − fill price). Přesný zbytek je zisk ze změny této referenční ceny při držené pozici. Identita cash + inventory × mid = capture + carry sedí; po finálním likvidačním marku a penalizaci sedí také přesné PnL. Čistý capture je jen 0,31 % výsledku. To neznamená, že pasivní obchodování není důležité: jeho +230 602,50 prakticky financuje −226 813,50 spread nákladu forecast takes.')
p(f'Carry při long pozici činil {n(S["carry_by_position"]["long"],2)}, při short pozici {n(S["carry_by_position"]["short"],2)}. Obě strany tedy přispívají výrazně. Toto rozdělení je přesné: mezi dvěma filly je pozice konstantní a její příspěvek je inventory_after × změna midpoint reference do dalšího fillu.')
heading('3. Jak jádro rozhoduje')
p('Základní lineární forecast kombinuje 25 příznaků: imbalance velikostí i počtů objednávek, druhou úroveň knihy, signed aggressive flow přes několik horizontů, recentní pohyby midu, spread, likviditu a dobu od posledního pohybu. K tomu se přičítá R3 residual signal. Zvláštní FV signal sleduje nové viditelné objednávky a jejich cenové offsety za 100 a 500 ms; filtruje velmi velké objednávky a některé párové inserce vzdálené 2 ms. Identifikace nových order ID i tento filtr jsou specifické součásti mechanismu.')
p('V běžném režimu se férová cena posouvá podle imbalance a forecastu. Pasivní kotace mají při spreadu 1 tick edge 0,2 pro zvyšování absolutní pozice a 0,1 pro její snižování. Při forecastu proti straně přes 0,6 strategie tuto kotaci stáhne. Takes potřebují signál nad 0,85 upravený online kalibrací, spread přesně 1, alespoň 30 lotů na opačném touchi, 100 ms od poslední změny midu a 200 ms cooldown. Nakupují či prodávají směrem k limitu ±100, nejvýše 200 lotů najednou.')
p('Volatilní režim se aktivuje z trailing 5s realizované volatility nad 1,5 ticku/√s. Stáhne pasivní kotace; VG_CAP=0 a VG_PULL_ALL=True. Pozice se tím automaticky nezavře. Forecast takes dál pracují s nižším prahem 0,5, cooldownem 50 ms, bez čekání od poslední změny a bez normální tail kalibrace. Zde se k take signálu přičítá FV signal. Momentum target VM_MODE=0 je vypnutý. V datech tomu odpovídá: všech 232 236 lotů vyplněných v režimu 1 patří do _take.')
p('TAKE_OVERSUB=True při take ruší stejnostranné pasivní kotace a uvolní jejich kapacitu před potvrzením cancelu. FILL_GUARD po fillech ruší nadbytečné kotace; _unwind zavírá skutečný přesah nad ±100. Send i cancel trvají 5 ms, takže dočasné překročení pásma je reálnou součástí této exekuce.')
heading('4. Exekuce a markouty: kde je vidět edge')
table(['Send site','Objem','Capture / lot','5 ms','100 ms','1 s','5 s','30 s'],[
    [r['group'],n(r['volume'])]+[n(r[k],3) for k in ['capture_per_lot','markout_5ms','markout_100ms','markout_1s','markout_5s','markout_30s']]
    for r in S['groups']['site']])
p('Tabulka ukazuje volume-weighted markout od skutečné fill ceny, takže zahrnuje zaplacený či získaný spread. Takes jsou po 5 ms na −0,415 ticku/lot, po 100 ms na −0,112 a po 1 s na +1,165. Cena se po takových fillech dostatečně často pohne jejich směrem. Pasivní filly začínají na +0,545 capture/lot, ale po 1 s zbyde jen +0,043: velkou část spreadu odnesou následné nepříznivé pohyby. Pasivní a agresivní větev se doplňují; z těchto skupin samotných nelze určit PnL po vypnutí kterékoli z nich.')
table(['Send site','Odeslané ordery','Alespoň jeden fill','Podíl fillovaných orderů','Vyplněno z požadovaného objemu'],[
    [r['site'],n(r['sent_orders']),n(r['filled_orders']),n(100*r['fill_order_fraction'],1)+' %',n(100*r['execution_fraction'],1)+' %'] for r in S['execution']])
p('Pasivní větev odešle 26 848 orderů, ale alespoň jeden fill získá jen 14,8 %. Takes získají fill v 98,9 % a vyplní 84,3 % požadovaných lotů. _side má i 149 taker lotů: LIMIT objednávka může být po 5ms transit marketable. Maker/taker tedy není totéž jako send site. Medián stáří fill segmentu je 5 ms, p99 1 631,85 ms; medián táhnou IOC filly.')
figure('execution')
heading('5. Signál, režim a nejtoxičtější fill skupina')
table(['Stav při fillu','Objem','1s markout / lot','5s markout / lot'],[
    ['Běžný režim','640 270','+0,214','+0,542'],['Volatilní režim','232 236','+1,738','+3,036'],
    ['Bez čekajícího cancelu','866 555','+0,664','+1,268'],['Během 5ms cancel transit','5 951','−5,815','−7,989']])
p('Cancel race tvoří 99 segmentů / 95 různých orderů / 5 951 lotů, jen 0,682 % objemu. Většinou jsou to maker filly, ale 149 lotů v této skupině bylo taker. Mají vysoký vstupní capture +0,598, přesto velmi špatný budoucí markout. Součet 1s markoutů této skupiny je přibližně −34,6 tisíce, jde však o překrývající se hypotetické držení jednotlivých lotů, nikoli o přesně vymazatelnou PnL ztrátu. Vypnutí všech takových fillů by změnilo pozici a další rozhodování.')
p('Fill skupiny podle signed send signálu také dávají smysl: signál pod −0,5 má 1s markout −1,229; signál 1 až 2 má +1,119 a nad 2 má +3,732. Nejde o čistou kalibrační křivku: skupiny míchají pasivní a agresivní ordery a zahrnují jen vyplněné případy. Pro běžný take bereme pred bez FV, pro volatilní take a pasivní kotace pred+FV, podle skutečné logiky strategie. Číselné detaily všech skupin jsou v summary.json.')
p('Markout používá poslední známý callback mid v požadovaném budoucím čase. Stopa zachycuje každou pozorovanou změnu midu a přibližně 100ms heartbeat; nejde o přesné kotace uvnitř matching sweepu. Například u 1s horizontu je medián stáří použité kotace 45 ms a p99 102 ms. Vyřazujeme horizonty za koncem stopy. Neuvádíme p-hodnoty ani nezaměňujeme 14 523 závislých fill segmentů za nezávislé pokusy.')
heading('6. Pozice, drawdown a penalizace')
table(['Veličina','Výsledek'],[['Čas long','2 970,820 s (49,51 %)'],['Čas short','3 024,857 s (50,41 %)'],
    ['Čas flat','4,316 s (0,072 %)'],['Čas přesně na |100|','4 662,987 s (77,72 %)'],
    ['Průměrná signed pozice','−0,898 lotu'],['Průměrná absolutní pozice','88,698 lotu'],
    ['Maximum |pozice|','300 lotů'],['Čas mimo ±100','69,528 ms'],['Penalizace při 10 000/s','695,28']])
p('Jádro tedy nese riziko téměř nepřetržitě a většinu času sedí u limitu. Není to strategie s malou průměrnou expozicí jen proto, že průměr signed inventory je blízko nule. Long a short se v čase vyruší, ale během špatného skoku může být plně na opačné straně. Celkem 13 unwind orderů uzavřelo 523 lotů přesahu; vypočtený čas v breach přesně reprodukuje penalizaci.')
p('Největší drawdown na přesné sekundové PnL křivce je 11 988 od 2935,006 do 2944,006 s; recovery v 2978,006 s. Hustší callback mark-to-mid equity ukazuje 12 517 mezi 2940,631 a 2943,967 s, recovery 2978,973 s. Jsou to dvě různá rozlišení a dvě různé oceňovací reference, proto je nelze zaměňovat. Baseline s riderem má na sekundové křivce drawdown 12 279: vyšší konečné PnL samo o sobě nezaručilo menší maximální propad.')
heading('7. Zisk v čase: není to jeden jackpot')
p('97 ze 100 minut je kladných. Medián minuty je +6 835; nejlepší pevná minuta +49 103 (4,62 % konečného zisku), nejlepších pět 16,28 %, deset 29,31 %. Kladné minuty dohromady +1 073 366,72, záporné −11 381. Minutová hranice začíná prvním eventem v 0,005934 s, poslední minuta končí přesným koncem souboru; celý součet se přesně rovná výsledku účtu.')
table(['Horizont','Nejlepší souvislé okno [s]','PnL','Nejhorší souvislé okno [s]','PnL'],[
    [h+' s',f'{S["windows"][h]["best"][0]["start_s"]:.3f}–{S["windows"][h]["best"][0]["end_s"]:.3f}',n(S['windows'][h]['best'][0]['pnl']),
     f'{S["windows"][h]["worst"][0]["start_s"]:.3f}–{S["windows"][h]["worst"][0]["end_s"]:.3f}',n(S['windows'][h]['worst'][0]['pnl'])] for h in ['1','5','30','60','300']])
p('I nejhorší celé 300s okno zůstalo kladné (+4 650). To je popis této jedné trajektorie, nikoli statistická garance. Žebříček používá přesně dlouhá okna na sekundové křivce; nepravidelný poslední vzorek se do žebříčku nezařazuje. Vybraná okna uvnitř stejného žebříčku se nepřekrývají, ale různě dlouhé žebříčky porovnávat součtem nelze.')
heading('8. Skoky: dobré trefy i rány do plné pozice')
p('Skok zde znamená jedinou změnu veřejně pozorovaného market midu alespoň o 5 ticků. Takových kroků je 110, při prahu 10 ticků 49 a při 20 ticků 30. Kroky vzdálené nejvýše 250 ms slučujeme do 64 shluků. V 52 z 64 byla pozice před prvním krokem ve směru čistého posunu shluku. Shluk není automaticky organizátorem označená změna skryté fair value; tu tato analýza nezná.')
p('Aproximace carry na samotných velkých callback krocích dává +99 225 u příznivě orientovaných shluků a −39 523,50 u ostatních, čistě +59 701,50. Celá aproximace ze všech callback změn dává +1 101 440; z toho pohyby menší než 5 ticků +1 041 738,50 (94,58 %). Přesný účetní carry je +1 059 516,50, tedy o 41 923,50 nižší. Callback aproximace nezachytí správně všechny intra-sweep změny a pořadí fillů ve stejném timestampu. Závěr je proto strukturální: velké viditelné skoky nejsou jediným ani dominantním zdrojem tohoto milionu. Přesnou část PnL bez skoků tato tabulka neměří.')
figure('jumps-carry')
table(['Čas [s]','Posun shluku','Pozice před','Přibl. carry velkých kroků','Δ equity ±1s'],[
    [f'{r.t_s:.3f}',f'{r.net_move:+.1f}',f'{r.inventory_before:+.0f}',n(r.approximate_step_carry),n(r.equity_pm1s)]
    for _,r in J.iloc[[int((J.t_s-v).abs().argmin()) for v in [170.418,1740.487,1394.151,2942.734,3387.615,4714.364,5245.987]]].iterrows()])
p('170,418 s: pozice −100 před poklesem midu z 9 933,5 o 136,5 ticku. Velké kroky přibližně +13 650, equity v ±1s +14 046. První blízký buy take přichází až +123,590 ms po začátku skoku. Podstatnou část pohybu účet zachytí už drženou short pozicí.')
p('1740,487 s: +100 před růstem o 129,5 ticku. Přibližně +12 950 z velkých kroků a +13 700 v ±1s. V intervalu ±150 ms nebyl žádný fill. Tohle je čistý příklad zásadního momentu, kde výsledek určuje předchozí inventory, nikoli extrémně rychlé nové obchodování.')
p('1394,151 s: jádro je −100 před růstem o 107,5 ticku, přibližná rána −10 750. Až +55,548 ms po začátku nakoupí 200 lotů a dostane se na +100; raw forecast při odeslání 2,881 a FV 1,266. Reaguje tedy směrově správně až po skoku, ale úvodní ztrátu tím nevrátí. Tento moment je zároveň největší přínos rideru v celé baseline.')
p('2942,734 s: jádro je +97 před poklesem o 90,5 ticku. Přibližně −8 778,50 jen z velkých kroků, equity v ±1s −10 867. Po 100 ms je stále +97. Tato situace leží uvnitř největšího drawdownu a ukazuje, že stažení pasivních kotací není totéž jako rychlé zavření držené expozice.')
p('3387,615 s: +100 před poklesem o 63,5 ticku. Těsně před skokem se navíc vyplní 4 a 30 buy lotů během čekajícího cancelu (−7,456 a −4,186 ms). Až +97,544 ms přijde sell take 200 lotů; raw forecast −1,125 a FV −2,617. V ±1s equity −6 702. Zde je konkrétně vidět kombinace opožděného zrušení a pozdějšího obrácení pozice.')
p('4714,364 s: +52 před poklesem o 62,5 ticku. Po +15,418 ms přijde sell take 98 lotů: raw forecast je ještě +0,166, ale FV −2,706, takže kombinace už správně ukazuje dolů. Po +67,484 ms dalších 4 loty; inventory za 100 ms −50. Je to názorný případ, kde FV mění znaménko rozhodnutí proti samotnému raw forecastu. Equity v ±1s přesto −2 926 kvůli původní long expozici.')
p('5245,987 s: +100 před růstem o 100 ticků. Velké kroky přibližně +10 000, equity v ±1s +11 674; v ±150 ms bez fillu. Spolu s okolním růstem jde o jádro nejlepšího 30s i 60s okna celého souboru. Detailní panely ukazují i pozdější otočky, ne pouze samotnou úspěšnou hranu skoku.')
for i in range(1,5):figure(f'events-{i}')
heading('9. Co přidává rider a dvě již dokončená vypnutí komponent')
p('Rider v celé baseline přidává +34 258, tj. +3,226 % proti jádru, za +630 lotů a +2 filled order ID. Z PnL křivek vycházejí hlavní 30s přírůstky +21 636 v 1365–1395 s, +7 104 v 2142–2172 s a +5 446 v 4982–5012 s. Dohromady +34 186, tedy 99,79 % finálního přírůstku. Tato tři okna se nepřekrývají. Neznamená to, že rider má přesně tři filly; každá změna jeho rozhodnutí může ovlivnit i pozdější expozici.')
p('Mechanismus rideru: za posledních 100 ms požaduje dřívější spread alespoň 3, tichý tape nejvýše 20 callbacků a jednostranné zavření spreadu na 1 tick pohybem alespoň 2 ticků. Ruší kotace, pošle IOC směrem k ±100 s povoleným slipem 2 a krátce převezme řízení. Potvrzení je pohyb o dalších 6 ticků, timeout 150 ms, cooldown 300 ms. RIDE_HOLD_US=0: po předání řízení běžnému jádru neprovádí automatické zavření standardní pozice ±100. Zvlášť narovnává pouze přesah nad limit. Detailní rider fill log není uložený, proto zde porovnáváme pouze přesné výsledné křivky.')
figure('rider')
table(['Uložená varianta','PnL','Rozdíl proti jádru','Objem'],[
    ['Jádro','1 061 985,72','0','872 506'],['Bez FV','939 625,88','−122 359,84','998 496'],
    ['Bez R3 residual','1 021 104,66','−40 881,06','858 086'],['Celá baseline s riderem','1 096 243,72','+34 258,00','873 136']])
p('Obě varianty bez komponent již doběhly před zastavením dalších replayů a mají uložené receipts; zde se pouze čtou. Bez FV se zobchodovalo o 125 990 lotů více a vydělalo o 122 359,84 méně. To je přímý protipříklad představě, že více vlastního volume automaticky vysvětluje vyšší PnL. Bez residualu se objem i PnL snížily. Tyto efekty jsou marginální změny celé trajektorie, ne účetně oddělitelné zisky komponent; nelze je sečíst. Další vypínání komponent se nedokončilo a žádná jeho čísla neuvádíme.')
heading('10. Je to dobrá strategie, nebo jen dobrý trh?')
p('Na této tape jsou konkrétní známky využitelného rozhodování: kladný 1s markout takes po spreadu, významný carry na long i short straně, téměř neutrální časová signed expozice a široce rozložený zisk. Dříve uložená kontrola držet −100 celý soubor má jen +44 241 a držet +100 −44 700; hlavní výsledek tedy není prosté svezení na celkovém poklesu trhu.')
p('Trh ale příležitosti poskytuje: minutové PnL koreluje s absolutním 1s pohybem midu 0,906, počtem market trades 0,741 a market volume 0,701. S vlastním obchodovaným objemem naopak −0,647. To jsou Pearson korelace 100 minut této jediné tape, nikoli kauzální důkaz. Pro tento účet je spíš důležitá velikost a směr chytaných pohybů než samotný turnover. Market grid pokrývá 1–5999 s a 7 705 309 lotů; neobsahuje přesný závěrečný zlomek sekundy, takže z něj neděláme přesné full-file participation ratio.')
p('Výsledek / vlastní objem je 1,217 ticku na lot. Při čistě mechanickém přidání poplatku 1 tick za každý již provedený lot by ze stejné neměnné trajektorie zbylo 189 479,72; účetní break-even takového konstantního poplatku je 1,217 ticku/lot. Simulátor poplatky nemá. Toto není nový fee backtest ani odhad dopadu většího sizingu: tape na naše objednávky nereaguje a kapacita při větším objemu změřená není.')
p('Nejpřesnější závěr: tady vydělává funkční kombinace výběru směru, exekuce a příznivého cenového pohybu. Tato analýza neoddělí přenositelnost do jiného generátoru trhu nebo skutečného trhu; všechny R4 řádky jsou TRAIN. Není důvod zpochybňovat známou baseline, ale není ani podklad nazývat tento jediný výsledek garancí univerzálního edge.')
heading('11. Co bych zkoumal dál podle tohoto rozboru')
p('První kandidát je životní cyklus cancel/replace: přesně změřit, zda lze méně doplňovat právě rušené pasivní kotace před nepříznivým pohybem a zachovat jejich běžný spread capture. Druhý je chování držené inventory při přechodu do volatility: oddělit užitečné držení trendu od dlouhého setrvání proti náhlému skoku, zejména kolem 2942,734 s. Třetí je filtr nepříznivě orientovaných pasivních fillů; signed send signal pod −0,5 je na tomto záznamu toxický. To jsou hypotézy pro příští změny, nikoli úpravy strategie provedené touto analýzou.')
p('Naopak bych nezačínal plošným zvyšováním volume ani vypnutím všech pasivních kotací: první nemá podporu ve zdejších datech, druhé by odstranilo větev financující agresivní vstupy. Ani zisk po vypnutí pasivní větve nebo takes neznáme; žádnou takovou nedokončenou variantu jsme do výsledků nedopočítali.')
heading('12. Evidence, reprodukce a meze zachráněných dat')
p('Pro nástroj rozboru platí: žádný import simulátoru, žádný subprocess, žádný capture režim, žádné nové přehrávání. Základní výpočty jsou v tools/r4_autopsy.py, tento report a grafy vytváří tools/r4_report.py. Výstupy summary.json, curve.csv, minutes.csv, jumps.csv a position-episodes.csv uchovávají podklady k tabulkám; no-fv.json a no-residual.json kopírují již uložené receipts. Pro každou figuru jsou SVG, PDF a PNG.')
p('Surové pozorovací tabulky zůstávají lokálně v git-ignored logs/autopsy. Zdroj renderu je součástí větve; jeho spuštění vyžaduje tato uložená pozorování a matplotlib 3.11.2. Samotné publikované odvozené CSV, tabulky a grafy lze prohlížet bez Pythonu. Surové simulátorové logy se necommitují.')
p('Pozorovací core replay před přerušením exportu již dokončil celou tape a prošel shodou s uloženým výsledkem. Přežily kompletní fill a order tabulky a přesná 6001bodová PnL křivka, byte-value shodná s původní core křivkou. Z nedokončeného ZIP exportu se zachránily pouze celé vektory t, mid, bid, ask, inv, cash a penalty, každý 89 957 bodů přes celý průběh. Signálové a režimové časové vektory se nedochovaly. Poslední callback bod je 50,619 ms před finálním market eventem; přesné konečné PnL proto bereme z dokončeného výsledku, ne extrapolací stopy.')
p('Kontroly tohoto offline průchodu: cash z fillů 107 281, signed objem +100, celkový objem 872 506, 7 191 unique filled order ID; návaznost inventory každého fillu; minimální send→fill 5 ms; čas mimo pásmo × 10 000/s přesně 695,28; účetní rozklad přesně 1 061 985,72; součet minut přesně totéž. Šest cílených unit testů navíc pokrývá účetní identitu na známém příkladu i 5 000 deterministicky generovaných operacích, chybějící referenci, as-of prefix a same-time hranice, drawdown a vyřazení nepravidelného konce z fixed-duration žebříčku. Tyto testy ověřují analytické výpočty, nikoli znovu strategii.')
p('Skoková ±okna se mohou překrývat a nesčítají se. Position episodes jsou úseky stejného znaménka pozice se změnou mark-to-mid equity, nikoli FIFO roundtrip trades; hranice vycházejí z callback stopy. Fill-conditioned signálová analýza neříká nic o nevyplněných market případech. Žádný uložený pnl_se nepoužíváme jako počet nezávislých opakování nebo důkaz významnosti.')
p('Strategie SHA256: '+S['provenance']['strategy_sha256']+'. CSV SHA256: 61c0b6d149e5e50806f1b09ba17fa69ac3e5d8d2cf884d6f11ce17b833af8a56. Branch clean/round4, výchozí HEAD 7bfef07f40fd0f5c66de31e735441cbd7ed52c57. Analýza: Dominik Huml / gpt-6.1-sol / high; 2026-11-08. Hash prokazuje identitu vstupu, nikoli sám správnost jeho významu.')
base='https://github.com/olexamatej/qminers-templated/blob/7bfef07f40fd0f5c66de31e735441cbd7ed52c57/'
sources=[('Forecast příznaky','strategies/baseline.py#L491'),('Rozhodovací pipeline a režim','strategies/baseline.py#L579'),
         ('Kalibrace take threshold','strategies/baseline.py#L1021'),('Take a pasivní exekuce','strategies/baseline.py#L1061'),
         ('Rider','strategies/baseline.py#L1176'),('Fill guard a unwind','strategies/baseline.py#L1251'),
         ('Pravidla ocenění a penalty','README.md#competition-at-a-glance'),('Původní celá baseline receipt','results/baseline-round4.json')]
md.append('\n'.join(f'- [{name}]({base+path})' for name,path in sources)+'\n')
body.append('<ul>'+''.join(f'<li><a href="{base+path}">{html.escape(name)}</a></li>' for name,path in sources)+'</ul>')
heading('Všechny nalezené jump shluky')
p('Celý seznam 64 shluků je i v jumps.csv. Δ equity v ±1s zahrnuje obchodování v okolí události a není izolovaným ziskem samotného skoku. Čas se počítá od počátku souboru; žádný reset účtu.')
body.append('<label class="filter">Hledat v tabulce <input id="search" placeholder="Např. 1394 nebo -100"></label>')
table(['t [s]','Posun','Pozice před','Velké kroky','Přibl. carry','Δ equity ±1s'],[
    [f'{r.t_s:.6f}',f'{r.net_move:+.1f}',f'{r.inventory_before:+.0f}',str(r.large_steps),n(r.approximate_step_carry),n(r.equity_pm1s)]
    for _,r in J.iterrows()])
(OUT/'README.md').write_text('\n'.join(md))
css='''body{max-width:1100px;margin:auto;padding:32px 24px 80px;font:17px/1.65 system-ui,sans-serif;color:#202832;background:white}h1{font-size:38px;line-height:1.2}h2{font-size:27px;margin-top:56px;line-height:1.3}p{max-width:92ch}.table{overflow:auto;margin:24px 0}table{border-collapse:collapse;width:100%;font-size:14px;font-variant-numeric:tabular-nums}th,td{border-bottom:1px solid #dce1e6;padding:10px 12px;text-align:right;white-space:nowrap}th:first-child,td:first-child{text-align:left}th{background:#f1f5f8}figure{margin:32px 0}figure svg{width:100%;height:auto}figcaption{font-size:14px;color:#515e6b;line-height:1.5}nav{display:flex;gap:10px;flex-wrap:wrap;border-bottom:1px solid #dce1e6;padding:16px 0}a{color:#175b9a}input{padding:8px;margin:12px}footer{font-size:14px;color:#515e6b;margin-top:48px}@media(max-width:600px){body{padding:20px 14px}h1{font-size:30px}h2{font-size:23px}figure{margin:24px -8px}table{font-size:12px}}'''
nav='<nav><a href="README.md">Text reportu</a><a href="summary.json">Čísla + provenance</a><a href="jumps.csv">Všechny skoky CSV</a><a href="minutes.csv">Minuty CSV</a><a href="curve.csv">PnL křivky CSV</a><a href="position-episodes.csv">Position episodes CSV</a></nav>'
script='''<script>const input=document.querySelector('#search');const table=input.parentElement.nextElementSibling;input.addEventListener('input',()=>{for(const r of table.querySelectorAll('tbody tr'))r.hidden=!r.textContent.toLowerCase().includes(input.value.toLowerCase())});</script>'''
page='<!doctype html><html lang="cs"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>R4 · rozborka jádra strategie</title><style>'+css+'</style><body>'+nav+''.join(body)+'<footer>Celý R4 je TRAIN · offline analýza uložených výsledků · clean/round4 · 2026-11-08</footer>'+script+'</body></html>'
(OUT/'index.html').write_text(page)
(OUT/'events-selected.json').write_text(json.dumps(EVENTS,indent=2)+'\n')
manifest=dict(renderer='matplotlib '+matplotlib.__version__,numpy=np.__version__,pandas=pd.__version__,
              source='tools/r4_report.py',figures=FIGURES,
              outputs={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in OUT.iterdir() if p.suffix in ['.svg','.pdf','.png']})
(OUT/'figures.json').write_text(json.dumps(manifest,indent=2)+'\n')
print('Rendered',len(FIGURES),'figures and',len(page),'HTML characters.')
