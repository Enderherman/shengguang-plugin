import yaml,re,sys
sys.path.insert(0,'/home/user/sky-block-plugin/sg-menu-caizhi')
import menu
src='/mnt/user-data/uploads/shengguang/_平衡_1229/r5/ty/caidan.yml'
d=yaml.safe_load(open(src,encoding='utf-8'));it=d['items']
for k in('tianfu','nongshu'): it.pop(k,None)
it['skills']['item']['lore'][-1]='&e左键看技能，右键点战斗天赋'
it['background']['slots']=[1,2,3,5,6,7,45,46,47,51,52]
it['info']['slot']=49
r=it['renwu'];r['slot']=4;r['item'].update(glow=True,lore=["&6不知道干啥？点这里","&f现在该做：&a砍 64 个原木","&f没领的奖励：&e1 &f份","","&f安家落户 → 深入地下 → 下界远征 → 终末之地","&f探险家、技能、每日委托","&f远征悬赏 · 地皮评选 · 野外奇遇 · 钓鱼大赛 · 藏宝图也在里面","&f新手教程：&e/xinshou","","&e点击打开 &f(/renwu)"])
for x in range(1,5):
    for i,(s,k) in enumerate(sorted((v['slot'],k) for k,v in it.items() if x*9<v.get('slot',-1)<x*9+8)): it[k]['slot']=x*9+1+i
yaml.safe_dump(d,open('/tmp/w/srv/plugins/zMenu/inventories/jiu.yml','w',encoding='utf-8'),allow_unicode=True,sort_keys=False)
# 新版：标题换翻译键，物品加标记
d['name']="<lang_or:sg.caidan:'圣光之城 · 生存一区'>" if len(sys.argv)<2 else sys.argv[1]
for k,v in it.items():
    m='cd_kong' if 'slots' in v else 'cd_'+(menu.BUTTONS[v['slot']][0] or 'touxiang')
    v['item'].setdefault('components',{})['custom-model-data']={'strings':['sg:'+m]}
    if k in('lobby','skills'): v['item']['components']['enchantment-glint-override']=False
# 横幅整条都能点
b=it['background']['slots'];import copy
for s in(2,3,5,6): b.remove(s)
q=copy.deepcopy(r);q.pop('slot');q['item'].pop('glow',None);q['slots']=[2,3,5,6];q['item'].update(material='GRAY_STAINED_GLASS_PANE');q['item']['components']['custom-model-data']={'strings':['sg:cd_kong']};it['renwu_heng']=q
yaml.safe_dump(d,open('/tmp/w/srv/plugins/zMenu/inventories/xin.yml','w',encoding='utf-8'),allow_unicode=True,sort_keys=False)
print({v['slot']:k for k,v in it.items() if 'slot' in v})
