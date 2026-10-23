// syntax check of the page script: osascript -l JavaScript check.js app.js   → "syntax ok, N chars" (throws on an error)
ObjC.import('Foundation');
function run(argv){
  const src = $.NSString.stringWithContentsOfFileEncodingError(argv[0], $.NSUTF8StringEncoding, null).js;
  try { new Function(src); } catch (e) { throw new Error('SYNTAX ERROR: ' + e.message); }
  return 'syntax ok, ' + src.length + ' chars';
}
