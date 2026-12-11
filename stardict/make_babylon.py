# This Python file uses the following encoding: utf-8
"""
Usage (Python 3):
python make_babylon.py pathToDicts dictId
e.g.
python make_babylon.py ../../Cologne_localcopy md

Ported to Python 3 in cleanup slice #484. The FSM tables used by the shared
transcoder must be present beside ``iast/transcoder.py`` (e.g. slp1_deva.xml);
the script checks for them before writing any output and fails with a clear
message instead of producing a partially converted .babylon file.
"""
import argparse
import re,codecs,os
from lxml import etree
import transcoder
import datetime
	
# Function to return timestamp
def timestamp():
	return datetime.datetime.now()

def add_tags1(x):
	global prevsutra
	m = re.search(u'^(.*)॥([१२३४५६७८९०। /-]*)॥',x)
	sutra = m.group(1).strip()
	num = m.group(2).strip()
	current_sutra = num.split(u'।')
	print(current_sutra)
	if len(current_sutra) != 3:
		print(current_sutra)
		prevsutra = current_sutra
		exit(0)
	result = '\n\n'+num+'|'+sutra+'|'+sutra+' '+num+'|'+num+' '+sutra+'\n'+sutra+' '+num+' <BR> '
	result = result.replace(u'।','.')
	return result

	

def require_tables(dictId):
	"""Fail before opening the output file if any needed FSM table is absent."""
	needed = ['slp1_deva.xml']
	# These dictionaries also transcode through the 'as' scheme below.
	if dictId in ('acc','ap90','ben','bhs','bur'):
		needed += ['as_slp1.xml', 'as_roman.xml']
	tabledir = transcoder.transcoder_get_dir()
	missing = [name for name in needed if not os.path.exists(os.path.join(tabledir,name))]
	if missing:
		raise SystemExit(
			"Missing transcoder table(s) %s in %s. Copy them from a CDSL "
			"utilities/transcoder directory beside iast/transcoder.py before "
			"exporting (see docs/TOOLING_MANUAL.md)." % (', '.join(missing), tabledir)
		)

if __name__=="__main__":
	parser = argparse.ArgumentParser(
		description=__doc__,
		formatter_class=argparse.RawDescriptionHelpFormatter,
	)
	parser.add_argument("pathToDicts", help="path to the dictionary directory")
	parser.add_argument("dictId", help="dictionary code, e.g. md")
	args = parser.parse_args()
	pathToDicts = args.pathToDicts
	dictId = args.dictId
	#dictList = ['acc','ae','ap','ap90','ben','bhs','bop','bor','bur','cae','ccs','gra','gst','ieg','inm','krm','mci','md','mw','mw72','mwe','pd','pe','pgn','pui','pw','pwg','sch','shs','skd','snp','stc','vcp','vei','wil','yat']

	meaningseparator = {'acc':('([ .])--',r'\g<1>BREAK --'), 'md':(';','BREAK'), 'ap90':('<b>[-]{2}([0-9]+)</b>',r'BREAK<b>\g<1></b>'), 'ben':(' <b>','BREAK <b>'), 'bhs':('([(]<b>[0-9]+</b>[)])',r'BREAK\g<1>'), 'bor':(' <br>',' BREAK'), 'bur':(';;','BREAK')}
	if dictId in meaningseparator:
		instr = meaningseparator[dictId][0]
		outstr = meaningseparator[dictId][1]
	require_tables(dictId)
	inputfile = pathToDicts+'/'+dictId+'/'+dictId+'xml/xml/'+dictId+'.xml'
	tree = etree.parse(inputfile)
	hw = tree.xpath("/"+dictId+"/H1/h/key1")
	entry =  tree.xpath("/"+dictId+"/H1/body")
	os.makedirs('output', exist_ok=True)
	outputfile = codecs.open('output/'+dictId+'.babylon','w','utf-8')
	counter = 0
	for x in range(len(hw)):
		# lxml returns bytes under Python 3; the transcoder works on text.
		heading1 = etree.tostring(hw[x], method='text', encoding='utf-8').decode('utf-8')
		if counter % 1000 == 0:
			print(counter)
		counter += 1
		#print heading1
		if dictId not in ['ae','mwe','bor']:
			heading = transcoder.transcoder_processString(heading1,'slp1','deva')
		else:
			heading = heading1
		#text = etree.tostring(entry[x], method='text', encoding='utf-8')
		# Decode before any re.sub/replace: lxml returns bytes under Python 3.
		html = etree.tostring(entry[x], method='html', encoding='utf-8').decode('utf-8')
		html = re.sub(r'\[Page[0-9+ abc-]+\]','',html)
		html = html.replace('<lb></lb>','')
		html = html.replace('<b>--Comp.</b>','BREAK<b>--Comp.</b>BREAK') # ap90
		html = html.replace(u'<b><s>º',u'BREAK<b><s>º') # ap90
		#print html.encode('utf-8')
		if dictId in meaningseparator and re.search(instr,html):
			html = re.sub(instr,outstr,html)
		html = re.sub(u'[(](<b><s>--[a-zA-Z]+</s>)',r'BREAK\g<1>',html) # ap90
		sanskrittext = re.findall('<s>([^<]*)</s>',html)
		html = re.sub(u'(<s>--[a-zA-Z]+</s>)',r'BREAK\g<1>',html) # ap90
		for sans in sanskrittext:
			html = html.replace('<s>'+sans+'</s>','<s>'+transcoder.transcoder_processString(sans,'slp1','deva')+'</s>')
		if dictId in ['ben']:
			html = html.replace(' <i>','BREAK <i>')
			html = html.replace('i. e.BREAK <i>','i.e. <i>')
		if dictId in ['bur']:
			italictext = re.findall('<i>([^<]*)</i>',html)
			for ital in italictext:
				rep = transcoder.transcoder_processString(ital,'as','slp1')
				rep = rep.replace(u'ç',u'S')
				rep = rep.replace(u'Ç',u'S')
				rep = transcoder.transcoder_processString(rep,'slp1','deva')
				html = html.replace('<i>'+ital+'</i>','<i>'+rep+'</i>')
		if dictId in ['acc','ap90','ben','bhs','bur']:
			html = transcoder.transcoder_processString(html,'as','roman')
			html = html.replace(u'ç',u'ś')
			html = html.replace(u'Ç',u'Ś')
			html = html.replace(u'[Pagē-',u'[Page 1-')
			html = html.replace(u'[Pagė',u'[Page 1-')
			html = html.replace(u'C¤:',u'Comm.')
			html = html.replace(u'n1',u'ṅ')
			html = html.replace(u'm5',u'ṃ') # ben
			html = html.replace(' --','BREAK --') # ap90
			html = html.replace(' <b>1</b>','BREAK<b>1</b>')
			html = re.sub('(<i>--[^<]*</i>)',r'BREAK\g<1>',html)
			html = html.replace('] ',']BREAK')
			html = html.replace('<s>(</s>','(')
			html = html.replace('<s>) </s>',') ')
		if dictId in ['bur']:
			html = html.replace(u'|',u'')

		html = html.replace('- ','')
		html = html.replace('&amp;','&')
		html = html.replace(u'î',u'ī')
		html = html.replace(u'â',u'ā')
		html = re.sub('[<][^>]*[>]','',html)
		html = html.replace('BREAK','<BR>')
		html = html.replace('<BR><BR>','<BR>')
		#html = html.replace('<BR>','\n')
		outputfile.write(heading+'\n')
		outputfile.write(html+'\n\n')
	outputfile.close()
		