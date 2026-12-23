const fs=require('fs');let s=fs.readFileSync('sprites.js','utf8');
s=s.replace("if(which=='crowd')","if(which=='world'){await p.evaluate(u=>load('/'+u),'water-cannon-upgrades/water-cannon-upgrades.glb');for(const [x,y] of [[0,0],...[1,2,3,4,5,6].flatMap(i=>[[i,0],[0,i]]),[3,1],[3,2],[4,1]]){await p.evaluate(a=>show(a),cannon(x,y));await S(`wc-${x}${y}`,900,1000,+process.argv[3],+process.argv[4],{box:[[-11,0,-9],[11,26,9]],fov:16})}}if(which=='crowd')");
fs.writeFileSync('sprites2.js',s);
