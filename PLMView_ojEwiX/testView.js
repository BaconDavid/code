const fs=require('fs'),s=fs.readFileSync('distribution.html','utf-8').split('<script>')[1].split('</script>')[0];
const els={},document={getElementById:id=>els[id]??={getContext:()=>({fillRect(){},clearRect(){},fillText(){}}),add(op){this.value ||= op.value},checked:true,value:id==='metric'?'cos':''}};
class Option{constructor(n,k){this.value=k}}
eval(s+`
for(let key of Object.keys(data))for(let k of ['SM','cos','rbf']){
  $('which').value=key;$('metric').value=k;draw();
  if($('stats').innerHTML.includes('NaN')||!fs.existsSync(o.base+'/'+k+'.csv'))throw Error(key);
  if(m*n!==arr[k].length)throw Error("bad size")
}
console.log('checked',Object.keys(data).length,'pairs')
`)
