# Camera-relative crops of the complete cover pose with the same key and fill.
light(1.28);portrait()
az=-44;el=1.8
a=radians(az);b=radians(el)
right=V((-sin(a),cos(a),0));up=V((-cos(a)*sin(b),-sin(a)*sin(b),cos(b)))
for label,x,y,span in [('Elbow',132,551,381),('Waist',345,669,445),('Knee',222,1174,385),('Ankle',201,1378,344),('Neck',340,237,242)]:
 c=V((0,8,901))+(right*(x-322)+up*(780-y))*(1847/1560)
 shot('Fold'+label,c,az,el,550,410,span,8)
