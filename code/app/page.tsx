"use client"

import type React from "react"

import { useState } from "react"
import { Button } from "@/components/ui/button"
import { Input } from "@/components/ui/input"
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card"
import { Label } from "@/components/ui/label"
import { MapPin, Loader2, Bike, Zap } from "lucide-react"
import { Badge } from "@/components/ui/badge"

type Station = {
  name: string
  available_bikes: number
  ebike: number
  available_bike_stands: number
  city: string
  distance: number
}

export default function BikesPage() {
  const [address, setAddress] = useState("")
  const [radius, setRadius] = useState("500")
  const [mapHtml, setMapHtml] = useState<string | null>(null)
  const [stations, setStations] = useState<Station[]>([])
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState<string | null>(null)

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault()

    if (!address.trim()) {
      setError("Veuillez entrer une adresse")
      return
    }

    setLoading(true)
    setError(null)

    try {
      const response = await fetch("/api/bike-map", {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify({ address, radius: Number.parseInt(radius) }),
      })

      if (!response.ok) {
        throw new Error("Erreur lors de la récupération de la carte")
      }

      const data = await response.json()
      setMapHtml(data.mapHtml)
      setStations(data.stations || [])
    } catch (err) {
      setError(err instanceof Error ? err.message : "Une erreur est survenue")
    } finally {
      setLoading(false)
    }
  }

  const getBikeAvailabilityColor = (bikes: number) => {
    if (bikes === 0) return "bg-red-500"
    if (bikes <= 5) return "bg-orange-500"
    return "bg-green-500"
  }

  return (
    <div className="min-h-screen flex gap-6 p-6 bg-gradient-to-br from-primary/5 to-secondary/5">
      <div className="flex flex-col gap-6 w-96">
        <Card className="border-2 shadow-lg">
          <CardHeader className="space-y-1 pb-4">
            <div className="flex items-center gap-2 mb-2">
              <div className="p-2 bg-primary/10 rounded-lg">
                <MapPin className="w-5 h-5 text-primary" />
              </div>
              <CardTitle className="text-2xl text-primary">Recherche</CardTitle>
            </div>
            <CardDescription>Localisez les stations de vélos près de chez vous</CardDescription>
          </CardHeader>
          <CardContent>
            <form onSubmit={handleSubmit} className="space-y-5">
              <div className="space-y-2">
                <Label htmlFor="address" className="text-sm font-medium">
                  Votre adresse
                </Label>
                <Input
                  id="address"
                  type="text"
                  placeholder="10 Rue de Rivoli, Paris"
                  value={address}
                  onChange={(e) => setAddress(e.target.value)}
                  disabled={loading}
                  className="h-11 border-2 focus-visible:ring-primary"
                />
              </div>

              <div className="space-y-2">
                <Label htmlFor="radius" className="text-sm font-medium">
                  Rayon de recherche (mètres)
                </Label>
                <Input
                  id="radius"
                  type="number"
                  placeholder="500"
                  value={radius}
                  onChange={(e) => setRadius(e.target.value)}
                  disabled={loading}
                  min="100"
                  max="5000"
                  step="100"
                  className="h-11 border-2 focus-visible:ring-primary"
                />
                <p className="text-xs text-muted-foreground">Distance maximale : 5000m</p>
              </div>

              {error && (
                <div className="text-sm text-destructive bg-destructive/10 p-3 rounded-lg border border-destructive/20">
                  {error}
                </div>
              )}

              <Button
                type="submit"
                className="w-full h-11 bg-primary hover:bg-primary/90 text-white shadow-md hover:shadow-lg transition-all"
                disabled={loading}
              >
                {loading ? (
                  <>
                    <Loader2 className="mr-2 h-5 w-5 animate-spin" />
                    Recherche en cours...
                  </>
                ) : (
                  <>
                    <MapPin className="mr-2 h-5 w-5" />
                    Trouver les stations
                  </>
                )}
              </Button>
            </form>
          </CardContent>
        </Card>

        {stations.length > 0 && (
          <Card className="border-2 shadow-lg">
            <CardHeader className="pb-3">
              <CardTitle className="text-lg flex items-center gap-2">
                <Bike className="w-5 h-5 text-primary" />
                Stations trouvées ({stations.length})
              </CardTitle>
            </CardHeader>
            <CardContent className="space-y-2 max-h-[500px] overflow-y-auto">
              {stations.map((station, index) => (
                <Card key={index} className="p-3 hover:shadow-md transition-shadow">
                  <div className="space-y-2">
                    <div className="flex items-start justify-between gap-2">
                      <h4 className="font-semibold text-sm leading-tight">{station.name}</h4>
                      <Badge variant="secondary" className="text-xs shrink-0">
                        {station.distance}m
                      </Badge>
                    </div>
                    <p className="text-xs text-muted-foreground">{station.city}</p>
                    <div className="flex items-center gap-3 text-xs">
                      <div className="flex items-center gap-1">
                        <div className={`w-2 h-2 rounded-full ${getBikeAvailabilityColor(station.available_bikes)}`} />
                        <span className="font-medium">{station.available_bikes} vélos</span>
                      </div>
                      {station.ebike > 0 && (
                        <div className="flex items-center gap-1 text-yellow-600">
                          <Zap className="w-3 h-3" />
                          <span>{station.ebike}</span>
                        </div>
                      )}
                      <div className="text-muted-foreground">{station.available_bike_stands} places</div>
                    </div>
                  </div>
                </Card>
              ))}
            </CardContent>
          </Card>
        )}
      </div>

      <div className="flex-1">
        {!mapHtml ? (
          <Card className="h-full flex items-center justify-center border-2">
            <CardContent className="text-center py-12">
              <div className="relative mb-6">
                <div className="absolute inset-0 bg-primary/10 blur-3xl rounded-full" />
                <Bike className="relative w-20 h-20 mx-auto text-primary" />
              </div>
              <h3 className="text-xl font-semibold mb-2 text-foreground">Trouvez vos vélos</h3>
              <p className="text-muted-foreground max-w-sm mx-auto">
                Entrez votre adresse et le rayon de recherche pour découvrir les stations de vélos disponibles autour de
                vous
              </p>
            </CardContent>
          </Card>
        ) : (
          <iframe
            srcDoc={mapHtml}
            className="w-full h-full rounded-lg border-2 shadow-lg"
            title="Carte des stations de vélos"
          />
        )}
      </div>
    </div>
  )
}
