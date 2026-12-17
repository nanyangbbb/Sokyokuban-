// node verify.cjs index.js solutions.csv
const fs=require('node:fs'),crypto=require('node:crypto'),assert=require('node:assert/strict')
const src=fs.readFileSync(process.argv[2],'utf8')
assert.equal(crypto.createHash('sha256').update(src).digest('hex'),'ec0fae712278de0648024c74ef1ce6b7a2f4368a0c4857b931df186bf0bacbb2')
const data=[...src.matchAll(/name:"(\w+)",puzzle:`([^`]+)`/g)]
const rows=fs.readFileSync(process.argv[3],'utf8').trim().split(/\r?\n/).slice(1)
assert.equal(rows.length,34)
function check(){
  rows.forEach((row,i)=>{
    const cols=row.split(','), level=JSON.parse(data[i][2])
    assert.equal(Tf.order[i],cols[1])
    assert.equal(data[i][1],cols[1])
    for(const j of [3,6]){
      let state=mD(gf)({...level,walls:level.walls||[]}), pushes=0
      const path=cols[j+2]
      assert.equal(path.length,+cols[j])
      for(const key of path){
        assert(!f_(gf)(state))
        const d=n_.directionalKey('Key'+key).value0
        state=Cf(gf)(b.value)(d)(state).value0
        assert(state,'illegal move in '+cols[1])
        if(state.history.value0.box instanceof m) pushes++
        state.animation=ya.value
      }
      assert(f_(gf)(state),cols[1])
      assert.equal(pushes,+cols[j+1])
    }
    console.log(i+1,cols[1],'OK')
  })
}
eval(src.replace('O1.main();',()=> '('+check.toString()+')();'))
