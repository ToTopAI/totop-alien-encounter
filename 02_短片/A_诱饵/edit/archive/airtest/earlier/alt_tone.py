"""Alternate articulation. Put pressure on air and a ragged throat rather than individual drips."""
def throat(t0):
    t=grid(1.17)
    u=t/1.17
    shape=gate(u,[(0,0),(.034,.1),(.075,.49),(.16,.91),(.253,.73),(.39,.88),(.64,.53),(.737,.64),(.856,.41),(.99,.14),(1,0)])
    # Uneven, decelerating folds. Couple the upper partials loosely to the breath.
    speed=gate(u,[(0,1.07),(.076,1.42),(.31,1.28),(.49,1.),(.658,1.09),(.894,.72),(1,.5)])
    f=108.*speed+air(t,2,23)*11.8+air(t,31,260)*8.
    p=TAU*cyc(f)
    g=np.sin(p)+.67*np.cos(p*1.46+.088*air(t,16,260))+.54*np.sin(TAU*cyc(.782*f+13.*air(t,7,18)))
    texture=.47*air(t,191,616)+.46*air(t,420,1698)+.43*air(t,2170,4019)
    growl=np.tanh(.98*g+.64*texture+.43*np.cos(p*3.+.41*texture))
    hiss=.201*air(t,1420,5108)+.36*air(t,498,1246)
    tone=growl*.65+.23*unit(band(growl,243,530))+.28*unit(band(growl,643,1200))
    y=(tone+(.51+.297*growl)*hiss)
    place(detail,t0,y*shape,.163,.045,.26)
    for side in [-.72,.72]:
        v=air(t,343,1546)*.5+air(t,1449,4190)*.28+air(t,3890,9680)*.25
        place(detail,t0+U(.003,.012),v*shape*(1.+.11*air(t,9,63)),.048,side,.073)
throat(8.765)

