/* Every production browser module is syntax-checked without executing the DOM. */
const {spawnSync}=require('node:child_process');
const path=require('node:path');
const files=[process.argv[2],...['board2d.js','history.js','commands.js','transport.js','panels.js','interaction.js','projection.js','diagnostics.js','collections.js','soundtrack.js','soundscape.js','music-director.js','community.js','story.js','academy.js','personal-lab.js','learning-journal.js','judgment.js','dream.js','rehearsal.js','private-transfer.js','seasons.js','layers.js','geography.js','journey.mjs'].map(name=>path.join('web',name))];
for(const file of files){
 if(!file)throw Error('Missing inline controller path');
 const result=spawnSync(process.execPath,['--check',file],{stdio:'inherit'});
 if(result.error)throw result.error;
 if(result.status!==0)process.exit(result.status||1);
 console.log('Syntax verified:',file);
}
