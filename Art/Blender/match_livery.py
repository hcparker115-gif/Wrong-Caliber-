"""Neutral paint references and representative player selections, all sRGB bytes."""
reference=('46594F','BD8C32','555A57')
presets={
 'black':('Night shift','24282B','DE7029','454B4C'),
 'cream':('Tea service','D8CEAE','792E28','827965'),
 'blue':('Clear skies pending','B5CBD5','F3F1E7','637886'),
 'yard':('Municipal property','536B5C','DDAC43','374842'),
 'red':('Return to sender','863E35','E3D5AF','463E3A'),
 'sand':('Dust included','AF956D','4A4237','74634D'),
 'ferry':('Last ferry','324B63','E1BB63','728589'),
 'plum':('Management reserve','594455','C4A478','3E3842'),
 'rescue':('On our way','AF5225','E5D9BA','424B4A'),
 'grey':('Primer is final','757C7D','2D383A','505C60')}
def recoat(material,path,scheme):
    """Use only the exported PNGs. Preserve lightness variation in linear light on each paint layer."""
    import bpy,wckit as w
    nt=material.node_tree;new=nt.nodes.new;link=nt.links.new
    bs=next(n for n in nt.nodes if n.type=='BSDF_PRINCIPLED')
    original=bs.inputs['Base Color'].links[0].from_socket
    c=new('ShaderNodeTexImage');c.image=bpy.data.images.load(str(path),check_existing=True)
    c.image.colorspace_settings.name='Non-Color'
    sep=new('ShaderNodeSeparateColor');link(c.outputs[0],sep.inputs[0])
    grey=new('ShaderNodeRGBToBW');link(original,grey.inputs[0])
    result=original
    for index,(src,dst) in enumerate(zip(reference,presets[scheme][1:])):
        value=sum(a*b for a,b in zip(w._hex('#'+src),(.2126,.7152,.0722)))
        ratio=new('ShaderNodeMath');ratio.operation='DIVIDE'
        link(grey.outputs[0],ratio.inputs[0]);ratio.inputs[1].default_value=value
        limit=new('ShaderNodeMath');limit.operation='MINIMUM';limit.inputs[1].default_value=1.55
        link(ratio.outputs[0],limit.inputs[0])
        color=new('ShaderNodeVectorMath');color.operation='SCALE'
        color.inputs[0].default_value=w._hex('#'+dst)[:3];link(limit.outputs[0],color.inputs['Scale'])
        delta=new('ShaderNodeVectorMath');delta.operation='SUBTRACT'
        link(color.outputs[0],delta.inputs[0]);link(original,delta.inputs[1])
        weighted=new('ShaderNodeVectorMath');weighted.operation='SCALE'
        link(delta.outputs[0],weighted.inputs[0]);link(sep.outputs[index],weighted.inputs['Scale'])
        add=new('ShaderNodeVectorMath');add.operation='ADD'
        link(result,add.inputs[0]);link(weighted.outputs[0],add.inputs[1]);result=add.outputs[0]
    link(result,bs.inputs['Base Color'])
if __name__=='__main__':
    import json
    from pathlib import Path
    def rgb(s):return list(bytes.fromhex(s))
    def scheme(cols):return {role:rgb(v) for role,v in zip(('main','trim','secondary'),cols)}
    data={'space':'sRGB8','reference':scheme(reference),
        'presets':[{'name':name,**scheme(colors)} for name,*colors in presets.values()]}
    (Path(__file__).resolve().parents[1]/'Concepts/MatchGuns/liveries.json').write_text(json.dumps(data,indent=2))
