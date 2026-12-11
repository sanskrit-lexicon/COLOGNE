"""xmlvalidate.py
   Use additional lxml module to validate an xml file against an
   external DTD file.
   Usage:
   python3 xmlvalidate.py <xmlfilename> <dtdfilename>
"""
import argparse

from lxml import etree


def validate(xmlfile,dtdfile):
 dtd = etree.DTD(dtdfile)
 tree = etree.parse(xmlfile)
 root = tree.getroot()
 status = dtd.validate(root)  # status is a Boolean
 if status:
  print("ok")
 else:
  errmsg=dtd.error_log.filter_from_errors()[0]
  print("Problem validating")
  print(errmsg)


def main(argv=None):
 parser = argparse.ArgumentParser(
  description=__doc__,
  formatter_class=argparse.RawDescriptionHelpFormatter,
 )
 parser.add_argument("xmlfile", help="XML file to validate")
 parser.add_argument("dtdfile", help="external DTD file")
 args = parser.parse_args(argv)
 validate(args.xmlfile, args.dtdfile)


if __name__ == "__main__":
 main()
