import {streetViews} from './reference.js'

// Add a feature by registering its factory here. Each receives the same metre
// coordinates, event stream, renderer and input. The menu pauses updates.
const modules=[streetViews]
export function gameplay(context) {
 const features=modules.map(setup=>setup(context))
 return {
   update(dt){for(const feature of features)feature.update?.(dt)},
   key(code){return features.some(feature=>feature.key?.(code))}
 }
}
