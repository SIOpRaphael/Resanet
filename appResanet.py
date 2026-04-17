#!/usr/bin/python3
# -*- coding: utf-8 -*-

from flask import *
from modeles import modeleResanet
from technique import datesResanet


app = Flask( __name__ )
app.secret_key = 'resanet'


@app.route( '/' , methods = [ 'GET' ] )
def index() :
	return render_template( 'vueAccueil.html' )

@app.route( '/usager/session/choisir' , methods = [ 'GET' ] )
def choisirSessionUsager() :
	return render_template( 'vueConnexionUsager.html' , carteBloquee = False , echecConnexion = False , saisieIncomplete = False )

@app.route( '/usager/seConnecter' , methods = [ 'POST' ] )
def seConnecterUsager() :
	numeroCarte = request.form[ 'numeroCarte' ]
	mdp = request.form[ 'mdp' ]

	if numeroCarte != '' and mdp != '' :
		usager = modeleResanet.seConnecterUsager( numeroCarte , mdp )
		if len(usager) != 0 :
			if usager[ 'activee' ] == True :
				session[ 'numeroCarte' ] = usager[ 'numeroCarte' ]
				session[ 'nom' ] = usager[ 'nom' ]
				session[ 'prenom' ] = usager[ 'prenom' ]
				session[ 'mdp' ] = mdp
				
				return redirect( '/usager/reservations/lister' )
				
			else :
				return render_template('vueConnexionUsager.html', carteBloquee = True , echecConnexion = False , saisieIncomplete = False )
		else :
			return render_template('vueConnexionUsager.html', carteBloquee = False , echecConnexion = True , saisieIncomplete = False )
	else :
		return render_template('vueConnexionUsager.html', carteBloquee = False , echecConnexion = False , saisieIncomplete = True)


@app.route( '/usager/seDeconnecter' , methods = [ 'GET' ] )
def seDeconnecterUsager() :
	session.pop( 'numeroCarte' , None )
	session.pop( 'nom' , None )
	session.pop( 'prenom' , None )
	return redirect( '/' )


@app.route( '/usager/reservations/lister' , methods = [ 'GET' ] )
def listerReservations() :
	tarifRepas = modeleResanet.getTarifRepas( session[ 'numeroCarte' ] )
	
	soldeCarte = modeleResanet.getSolde( session[ 'numeroCarte' ] )
	
	solde = '%.2f' % ( soldeCarte , )

	aujourdhui = datesResanet.getDateAujourdhuiISO()

	jours = ["Lundi", "Mardi", "Mercredi", "Jeudi", "Vendredi", "Lundi", "Mardi", "Mercredi", "Jeudi", "Vendredi"]

	datesPeriodeISO = datesResanet.getDatesPeriodeCouranteISO()
	
	datesResas = modeleResanet.getReservationsCarte( session[ 'numeroCarte' ] , datesPeriodeISO[ 0 ] , datesPeriodeISO[ -1 ] )
	
	dates = []
	for uneDateISO in datesPeriodeISO :
		uneDate = {}
		uneDate[ 'iso' ] = uneDateISO
		uneDate[ 'fr' ] = datesResanet.convertirDateISOversFR( uneDateISO )
		
		if uneDateISO <= aujourdhui :
			uneDate[ 'verrouillee' ] = True
		else :
			uneDate[ 'verrouillee' ] = False

		if uneDateISO in datesResas :
			uneDate[ 'reservee' ] = True
		else :
			uneDate[ 'reservee' ] = False
			
		if soldeCarte < tarifRepas and uneDate[ 'reservee' ] == False :
			uneDate[ 'verrouillee' ] = True
			
			
		dates.append( uneDate )
	
	if soldeCarte < tarifRepas :
		soldeInsuffisant = True
	else :
		soldeInsuffisant = False
		
	
	return render_template( 'vueListeReservations.html' , jours = jours,  laSession = session , leSolde = solde , lesDates = dates , soldeInsuffisant = soldeInsuffisant )

	
@app.route( '/usager/reservations/annuler/<dateISO>' , methods = [ 'GET' ] )
def annulerReservation( dateISO ) :
	modeleResanet.annulerReservation( session[ 'numeroCarte' ] , dateISO )
	modeleResanet.crediterSolde( session[ 'numeroCarte' ] )
	return redirect( '/usager/reservations/lister' )
	
@app.route( '/usager/reservations/enregistrer/<dateISO>' , methods = [ 'GET' ] )
def enregistrerReservation( dateISO ) :
	modeleResanet.enregistrerReservation( session[ 'numeroCarte' ] , dateISO )
	modeleResanet.debiterSolde( session[ 'numeroCarte' ] )
	return redirect( '/usager/reservations/lister' )

@app.route( '/usager/mdp/modification/choisir' , methods = [ 'GET' ] )
def choisirModifierMdpUsager() :
	soldeCarte = modeleResanet.getSolde( session[ 'numeroCarte' ] )
	solde = '%.2f' % ( soldeCarte , )
	
	return render_template( 'vueModificationMdp.html' , laSession = session , leSolde = solde , modifMdp = '' )

@app.route( '/usager/mdp/modification/appliquer' , methods = [ 'POST' ] )
def modifierMdpUsager() :
	ancienMdp = request.form[ 'ancienMDP' ]
	nouveauMdp = request.form[ 'nouveauMDP' ]
	
	soldeCarte = modeleResanet.getSolde( session[ 'numeroCarte' ] )
	solde = '%.2f' % ( soldeCarte , )
	
	if ancienMdp != session[ 'mdp' ] or nouveauMdp == '' :
		return render_template( 'vueModificationMdp.html' , laSession = session , leSolde = solde , modifMdp = 'Nok' )
		
	else :
		modeleResanet.modifierMdpUsager( session[ 'numeroCarte' ] , nouveauMdp )
		session[ 'mdp' ] = nouveauMdp
		return render_template( 'vueModificationMdp.html' , laSession = session , leSolde = solde , modifMdp = 'Ok' )


@app.route( '/gestionnaire/session/choisir' , methods = [ 'GET' ] )
def choisirSessionGestionnaire() :
	return render_template( 'vueConnexionGestionnaire.html', echecConnexion = False , saisieIncomplete = False )

@app.route( '/gestionnaire/seConnecter' , methods = [ 'POST' ] )
def seConnecterGestionnaire() :
	nomConnexion = request.form[ 'nom' ]
	mdp = request.form[ 'mdp' ]

	if nomConnexion != '' and mdp != '' :
		gestionnaire = modeleResanet.seConnecterGestionnaire( nomConnexion , mdp )
		if len(gestionnaire) != 0 :
			
			session[ 'nom' ] = gestionnaire[ 'nom' ]
			session[ 'prenom' ] = gestionnaire[ 'prenom' ]
				
			return redirect( '/gestionnaire/personnelsAvecCarte/lister' )
				
		else :
			return render_template('vueConnexionGestionnaire.html', carteBloquee = False , echecConnexion = True , saisieIncomplete = False )
	else :
		return render_template('vueConnexionGestionnaire.html', carteBloquee = False , echecConnexion = False , saisieIncomplete = True)

@app.route( '/gestionnaire/seDeconnecter' , methods = [ 'GET' ] )
def seDeconnecterGestionnaire() :
	session.pop( 'nom' , None )
	session.pop( 'prenom' , None )
	return redirect( '/' )


@app.route( '/gestionnaire/personnelsAvecCarte/lister' , methods = [ 'GET' ])
def listerPersonnelsAvecCarte():

	listePersonnelsAvecCarte = modeleResanet.getPersonnelsAvecCarte()

	return render_template( 'vuePersonnelAvecCarte.html' ,listePersonnelsAvecCarte = listePersonnelsAvecCarte)


@app.route( '/gestionnaire/personnelsSansCarte/lister' , methods = [ 'GET' ])
def listerPersonnelsSansCarte():

	listePersonnelsSansCarte = modeleResanet.getPersonnelsSansCarte()

	return render_template( 'vuePersonnelSansCarte.html', listePersonnelsSansCarte = listePersonnelsSansCarte )


@app.route( '/gestionnaire/carte/bloquer/<numCarte>' , methods = [ 'GET' ])
def bloquerCarte(numCarte):

	bloquerCarte = modeleResanet.bloquerCarte(numCarte)

	return redirect( '/gestionnaire/personnelsAvecCarte/lister' )


@app.route( '/gestionnaire/carte/activer/<numCarte>' , methods = [ 'GET' ])
def activerCarte(numCarte):

	activerCarte = modeleResanet.activerCarte(numCarte)

	return redirect( '/gestionnaire/personnelsAvecCarte/lister' )


@app.route( '/gestionnaire/carte/reinitialiserMdp/<numCarte>' , methods = [ 'GET' ])
def reinitialiserMdpCarte( numCarte ):

	reinitialiserMdp = modeleResanet.reinitialiserMdp( numCarte )
	alertReinitialiserMdp = True

	return redirect( '/gestionnaire/personnelsAvecCarte/lister' )


@app.route( '/gestionnaire/carte/endAlertReinitialiserMdp/' , methods = [ 'GET' ])
def endAlertreinitialiserMdpCarte():

	alertReinitialiserMdp = False

	return redirect( '/gestionnaire/personnelsAvecCarte/lister' )

@app.route( '/gestionnaire/personnelSansCarte/creerCarte/<matricule>' , methods = [ 'GET' ])
def personnelCreerCarte(matricule):

	creerCompte = modeleResanet.creerCarte(matricule)

	return redirect( '/gestionnaire/personnelsSansCarte/lister' )

@app.route( '/gestionnaire/crediterCarte/redirectCrediter/<numCarte>' , methods = [ 'GET' ])
def redirectCarte(numCarte):

	numCarte = numCarte

	return render_template( 'vueCrediterCarte.html' ,numCarte = numCarte )


@app.route( '/gestionnaire/crediterCarte/appliquer/<numCarte>' , methods = [ 'POST' ])
def crediterCarte(numCarte):

	montant = request.form[ 'montant' ]
	pCrediter = modeleResanet.crediterCarte(numCarte, montant)

	return redirect( '/gestionnaire/personnelsAvecCarte/lister' )

@app.route( '/gestionnaire/personnelAvecCarte/historique/<numCarte>' , methods = [ 'GET' ])
def HistoriqueReservationsCarte(numCarte):
	
	historique = modeleResanet.getHistoriqueReservationsCarte( numCarte ) 

	return render_template( 'vueHistoriqueReservation.html' ,numCarte = numCarte, historique = historique)

@app.route( '/gestionnaire/reservation/date' , methods = [ 'POST' ])
def reservationDate():

	date = request.form[ 'date' ]

	dateResa = modeleResanet.getReservationsDate(date)
	
	return render_template( 'vueReservationDate.html' ,dateResa = dateResa, date = date)

if __name__ == '__main__' :
	app.run( debug = True , host = '0.0.0.0' , port = 5000 )
