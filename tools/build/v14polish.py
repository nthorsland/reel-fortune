# ================= v14 polish (Nate's 12-item list) =================
R("/* ================= STORY ENGINE: quest types for the Starfall Ark story",open('/home/claude/mob/polish14.js').read()+"\n/* ================= STORY ENGINE: quest types for the Starfall Ark story")
# fewer obstacles: about 40% of the loose rock/bush tiles stay (same random sequence, so everything else on the island is unchanged)
R("if(r<.1&&get(x,y-1)!=HOUSE)set(x,y,TREE);else if(r<.12)set(x,y,ROCK)}","if(r<.1&&get(x,y-1)!=HOUSE)set(x,y,TREE);else if(r<.12&&((x*7919+y*104729+i*31)%10)<4)set(x,y,ROCK)}")
# fewer big land boulders: 3 per island instead of 5
R("for(const p of landSpots(W,5,i*7+3,6)){","for(const p of landSpots(W,3,i*7+3,6)){")
# action button label for Brian
R("ichest:'Open',iwater:'Cast',shore:'Dock',call:'Call',","ichest:'Open',iwater:'Cast',shore:'Dock',call:'Call',brian:'Shoo!',")
