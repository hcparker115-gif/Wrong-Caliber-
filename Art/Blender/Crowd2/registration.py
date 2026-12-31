"""Projection anchors in the original invented skin references, in pixels per cell."""
from spec import *
import cv2
crew={
 'Rail':(260,192,324,186,186,266,334,424,138,380),
 'Postman':(257,189,327,177,177,268,333,419,141,380),
 'Baker':(262,196,329,166,165,228,300,425,100,422),
 'Gown':(266,188,335,188,187,265,344,426,135,384),
 'Shop':(263,193,333,211,212,304,358,426,141,377),
 'Guard':(267,190,337,170,169,236,312,431,128,411)}
def source(k):
 if k in ('Docker','Hazmat'):return cv2.imread(str(here/'Reference/Docker.png')),(.5,.358,.645,.378,.398,.529,.691,.953,.206,.79)
 if k in crew:
  i=list(crew).index(k);r,c=divmod(i,3)
  return cv2.imread(str(here/'Reference/Shift.png'))[512*r:512*r+512,512*c:512*c+512],tuple(x/512 for x in crew[k])
 return south(k)

depot={
 'Ground':(450,378,518,147,145,241,314,410,295,606),
 'Clerk':(445,373,501,119,121,220,323,423,323,566),
 'Soldier':(452,377,525,155,151,251,325,431,302,592),
 'Bloom':(447,365,512,131,128,226,298,396,301,580)}
def south(k):
 i=list(depot).index(k);r,c=divmod(i,2)
 return cv2.imread(str(here/'Reference/Depot.png'))[443*r:443*r+443,887*c:887*c+887],tuple(a/(887 if j in [0,1,2,8,9] else 443) for j,a in enumerate(depot[k]))
