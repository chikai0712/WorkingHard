#!/usr/bin/env python
# -*- coding: UTF-8 -*-

import urllib.request
import urllib.error

def Space(j):
	i = 0
	while i<=j:
		print(" ", end="")
		i+=1


def findAdmin():
	f = open("link.txt","r")
	link = input("\nEnter Site Name \n(ex : example.com or www.example.com ): ")
	print ("\n\nAvilable links : \n")
	while True:
		sub_link = f.readline().strip()
		if not sub_link:
			break
		req_link = "http://"+link+"/"+sub_link
		req = urllib.request.Request(req_link)
		try:
			response = urllib.request.urlopen(req)
		except urllib.error.HTTPError as e:
			continue
		except urllib.error.URLError as e:
			continue
		else:
			print ("OK => ",req_link)

def Credit():
	Space(9); print ("#####################################")
	Space(9); print ("#   +++ Admin Panel Finder v1 +++   #")
	Space(9); print ("#     Script by HexSec Community    #")
	Space(9); print ("#      Telegram: @hexsec_tools      #")
	Space(9); print ("#####################################")

Credit()
findAdmin()
